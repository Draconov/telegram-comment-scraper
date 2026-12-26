import argparse,zipfile,pathlib,json,hashlib,io
from collections import Counter
from importlib.metadata import version
import numpy as np,pandas as pd,scipy.sparse as sp,spacy,sklearn,xgboost
from sklearn.feature_extraction.text import CountVectorizer,TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from sklearn.manifold import TSNE
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.metrics import accuracy_score,precision_recall_fscore_support
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
p=argparse.ArgumentParser(); p.add_argument('archive', help='Historical export directory/ZIP or standard labeled CSV (see --input-format)'); p.add_argument('--out',default='results'); p.add_argument('--full',action='store_true'); p.add_argument('--uk-model',default='youscan/ukr-roberta-base'); p.add_argument('--reviewed-csv'); p.add_argument('--input-format', choices=['legacy-archive','labeled-csv'], default='legacy-archive'); p.add_argument('--profile', type=pathlib.Path, help='Language profile JSON (required for labeled CSV)'); p.add_argument('--annotation-path', default='annotations 2/validation_sample_annotator_A.csv'); p.add_argument('--key-path', default='validation_sample_2026-08-24_20-10-18/validation_sample_key.csv'); args=p.parse_args()
if args.input_format == 'labeled-csv' and args.profile is None: p.error('--profile is required with --input-format labeled-csv')
if args.profile and args.input_format != 'labeled-csv': p.error('Use labeled-csv mode with a custom profile; legacy mode is the historical Ukrainian adapter.')
profile_path=args.profile or pathlib.Path(__file__).with_name('profiles')/'ukrainian.json'
profile=json.loads(profile_path.read_text(encoding='utf-8'))
required_profile={'language','spacy_language','spacy_model','multilingual_checkpoint','multilingual_revision','language_checkpoint','language_revision'}
if set(profile)!=required_profile or any(not isinstance(v,str) or not v.strip() for v in profile.values()): p.error('Profile must contain exactly the seven nonempty string fields documented in the README.')
if not args.profile:
    profile['language_checkpoint']=args.uk_model
    profile['language_revision']='refs/pr/2' if args.uk_model=='youscan/ukr-roberta-base' else 'main'
local_rep='UkrBERT' if not args.profile else 'LanguageBERT'

out=pathlib.Path(args.out); 
if out.exists() and any(out.iterdir()): p.error('Choose a fresh, empty output directory to prevent stale artifacts.')
out.mkdir(parents=True,exist_ok=True); (out/'figures').mkdir(exist_ok=True)
def save(d,n): d.to_csv(out/n,index=False,encoding='utf-8-sig')

def json_default(value):
    """Serialize metadata containers returned by different library versions."""
    if isinstance(value, (set, frozenset)):
        return sorted(value, key=str)
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, pathlib.Path):
        return str(value)
    raise TypeError(f'Object of type {type(value).__name__} is not JSON serializable')

input_path = pathlib.Path(args.archive).expanduser().resolve()
if args.input_format=='labeled-csv':
    if not input_path.is_file(): p.error('Labeled CSV must be an existing file.')
    input_kind='labeled-csv'; input_names=[]
elif input_path.is_dir():
    input_kind = 'folder'
    input_names = sorted(f.relative_to(input_path).as_posix() for f in input_path.rglob('*.csv') if f.is_file())
elif input_path.is_file() and zipfile.is_zipfile(input_path):
    input_kind = 'zip'
    with zipfile.ZipFile(input_path) as archive:
        input_names = sorted(info.filename for info in archive.infolist() if not info.is_dir())
else:
    p.error(f'Input must be an existing export directory or ZIP archive: {input_path}')

input_files = {}
def read(suffix):
    suffix = suffix.lstrip('/')
    names = [name for name in input_names if name == suffix or name.endswith('/' + suffix)]
    if len(names) != 1:
        raise ValueError(f'Expected exactly one input matching {suffix!r}; found {len(names)}: {names}. Select a single export folder.')
    name = names[0]
    if input_kind == 'folder':
        raw = (input_path / name).read_bytes()
    else:
        with zipfile.ZipFile(input_path) as archive:
            raw = archive.read(name)
    input_files[suffix] = {'path': name, 'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw)}
    return pd.read_csv(io.BytesIO(raw), keep_default_na=False)

if args.input_format == 'labeled-csv':
    raw=input_path.read_bytes()
    input_files['labeled_csv']={'path':input_path.name,'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)}
    a=pd.read_csv(io.BytesIO(raw),keep_default_na=False,dtype=str)
    required={'ID','Text','Source','OFF','TYPE','TARGET'}
    if not required.issubset(a.columns): raise ValueError(f'Missing CSV fields: {sorted(required-set(a.columns))}')
    if a.ID.str.strip().eq('').any() or not a.ID.is_unique: raise ValueError('ID must be nonempty and unique.')
    x=a.rename(columns={'ID':'sample_id','Text':'text'}).copy()
    if 'Date' not in x: x['Date']=''
    if 'parent_post_text' not in x: x['parent_post_text']=''
    if x.Source.str.strip().eq('').any(): raise ValueError('Source must be nonempty; use a pseudonym.')
    dates=pd.to_datetime(x.Date,format='ISO8601',errors='coerce',utc=True)
    vs=x.Source.str.strip().ne(''); vd=x.Date.str.strip().eq('')|dates.notna()
    x['Date']=dates.dt.strftime('%Y-%m-%dT%H:%M:%SZ').fillna('')
    x['context_label']=x.OFF.map({'O':'offensive','N':'non_offensive','REVIEW':'uncertain'})
    x['usage_type']=''; x['target_type']=''; x['Review_priority']=np.where(x.OFF.eq('REVIEW'),'HIGH','STANDARD')
    status='User-supplied hierarchical labels; provenance requires supporting records'
    if not (x.OFF.isin(['O','N','REVIEW']).all() and x.loc[x.OFF.eq('O'),'TYPE'].isin(['TIN','UNT']).all() and x.loc[~x.OFF.eq('O'),'TYPE'].eq('NA').all() and x.loc[x.TYPE.eq('TIN'),'TARGET'].isin(['IND','GRP','OTH']).all() and x.loc[~x.TYPE.eq('TIN'),'TARGET'].eq('NA').all()): raise ValueError('Invalid OFF/TYPE/TARGET hierarchy; see classification README.')
else:
    a=read(args.annotation_path)
    k=read(args.key_path)
    s=read('sources.csv')
    
    x=a.merge(k[['sample_id','source_id','source']],on='sample_id',suffixes=('','_key'),validate='one_to_one'); assert len(x)==len(a) and x.source.eq(x.source_key).all()
    vs=x.source_id.isin(s.source_id); dates=pd.to_datetime(x.date,format='ISO8601',errors='coerce',utc=True); vd=dates.notna()
    x['Source']=x.source_id.str.replace('src_','S',regex=False).where(vs,'UNVERIFIED'); x['Date']=dates.dt.strftime('%Y-%m-%dT%H:%M:%SZ').fillna(''); x['OFF']=x.context_label.map({'offensive':'O','non_offensive':'N','uncertain':'REVIEW'})
    # Proposed mapping, not fresh human annotations: target presence is only a proxy for targeted offense.
    x['TYPE']='NA'; x['TARGET']='NA'; o=x.OFF.eq('O'); t=o & x.target_type.isin(['individual','group','institution','event_or_object']); x.loc[o,'TYPE']='UNT'; x.loc[t,'TYPE']='TIN'; x.loc[t,'TARGET']=x.loc[t,'target_type'].map({'individual':'IND','group':'GRP','institution':'OTH','event_or_object':'OTH'})
    x['Review_priority']=np.where(o & (x.usage_type.isin(['general_profanity','sexual_vulgarity']) | x.target_type.isin(['self','event_or_object','none','uncertain'])),'HIGH',np.where(o,'STANDARD',np.where(x.OFF.eq('REVIEW'),'HIGH','OFF only')))
    status='Archived OFF; provisional TYPE/TARGET mapping; provenance not independently verified'
if args.reviewed_csv:
    review_raw=pathlib.Path(args.reviewed_csv).read_bytes(); input_files['reviewed_csv']={'path':pathlib.Path(args.reviewed_csv).name,'sha256':hashlib.sha256(review_raw).hexdigest(),'bytes':len(review_raw)}
    rv=pd.read_csv(io.BytesIO(review_raw),keep_default_na=False,dtype=str).set_index('ID'); assert rv.index.is_unique and set(rv.index)==set(x.sample_id)
    for c in ['OFF','TYPE','TARGET']: x[c]=x.sample_id.map(rv[c])
    assert x.OFF.isin(['O','N','REVIEW']).all() and x.loc[x.OFF.eq('O'),'TYPE'].isin(['TIN','UNT']).all() and x.loc[~x.OFF.eq('O'),'TYPE'].eq('NA').all() and x.loc[x.TYPE.eq('TIN'),'TARGET'].isin(['IND','GRP','OTH']).all() and x.loc[~x.TYPE.eq('TIN'),'TARGET'].eq('NA').all()
    status='Labels supplied in reviewed CSV; provenance requires supporting records'
normalized=x.text.str.strip().str.replace(r'\s+',' ',regex=True).str.casefold(); eligible=vs&vd&x.OFF.isin(['O','N'])&normalized.ne(''); dup=pd.Series(False,index=x.index); dup.loc[eligible]=normalized[eligible].duplicated(); x['Exclusion']=np.select([~vs|~vd,~x.OFF.isin(['O','N']),normalized.eq(''),dup],['Invalid source/date','Uncertain OFF','Empty text','Duplicate normalized text'],default=''); x['Included']=x.Exclusion.eq(''); x['Label_status']=status
cols=['sample_id','text','Source','Date','OFF','TYPE','TARGET','Included','Exclusion','Review_priority','context_label','usage_type','target_type','Label_status']; allrows=x[cols].rename(columns={'sample_id':'ID','text':'Text'}); save(allrows,'dataset_review.csv'); d=allrows[allrows.Included].reset_index(drop=True); save(d,'dataset_experimental.csv')
blind=x[['sample_id','text','Source','Date','parent_post_text']].rename(columns={'sample_id':'ID','text':'Text'}).assign(OFF='',TYPE='',TARGET='',notes=''); save(blind,'blind_human_review.csv')
print('dataset',len(d),{q:d[q].value_counts().to_dict() for q in ['OFF','TYPE','TARGET']},flush=True)
try: nlp=spacy.load(profile['spacy_model']); tokenizer_name=profile['spacy_model']
except OSError:
    if args.full: raise
    nlp=spacy.blank(profile['spacy_language']); nlp.add_pipe('sentencizer'); tokenizer_name=f"spaCy blank {profile['spacy_language']} + rule-based sentencizer (fallback)"
texts=d.Text.tolist()
if not texts:
    raise ValueError('No eligible messages remain after dataset validation.')
if nlp.lang != profile['spacy_language']: raise ValueError(f"spaCy language mismatch: {nlp.lang} != {profile['spacy_language']}")
# Refuse undersized/missing classes before training rather than reporting a misleading complete run.
for dim, expected in {'OFF':{'O','N'},'TYPE':{'TIN','UNT'},'TARGET':{'IND','GRP','OTH'}}.items():
    subset=d.loc[d[dim].ne('NA'),dim]; counts=subset.value_counts()
    if set(counts.index)!=expected or counts.min()<2: raise ValueError(f'{dim}: all expected classes with at least two records required.')
    try:
        tr,te=train_test_split(subset,test_size=.2,random_state=42,stratify=subset)
    except ValueError as exc: raise ValueError(f'{dim}: insufficient records for stratified 80/20 split') from exc
    if set(tr)!=expected or set(te)!=expected: raise ValueError(f'{dim}: every class must occur in both train and test partitions; collect more examples.')
if len(texts)<=30: raise ValueError('At least 31 eligible texts are required for t-SNE perplexity 30.')
docs=list(nlp.pipe(texts,batch_size=64)); tokens=[[t.text.lower() for t in doc if not t.is_space] for doc in docs]; stops=nlp.Defaults.stop_words
f=pd.DataFrame({'ID':d.ID,'Source':d.Source,'OFF':d.OFF,'TYPE':d.TYPE,'TARGET':d.TARGET,'sentences':[len(list(doc.sents)) for doc in docs],'words':[len(t) for t in tokens],'characters':[len(t) for t in texts],'unique_words':[len(set(t)) for t in tokens]}); save(f,'text_statistics.csv')
stats=[]
for dim in ['All','Source','OFF','TYPE','TARGET']:
    for name,g in ([('All',f)] if dim=='All' else f[f[dim]!='NA'].groupby(dim)):
        row={'dimension':dim,'value':name,'n':len(g)}
        for c in ['sentences','words','characters','unique_words']:
            for op in ['min','max','mean']: row[f'{c}_{op}']=getattr(g[c],op)()
        stats.append(row)
save(pd.DataFrame(stats),'group_statistics.csv')
def identity(v): return v
filtered=[[t for t in row if t not in stops] for row in tokens]
def vec(name):
    vectorizer_class = CountVectorizer if name == 'ngrams' else TfidfVectorizer
    vectorizer = vectorizer_class(
        tokenizer=identity,
        preprocessor=identity,
        lowercase=False,
        ngram_range=(1, 3) if name == 'ngrams' else (1, 1),
    )
    # Custom tokenization does not use a regex token pattern. None is supported
    # at runtime; set_params avoids the overly narrow constructor type stub.
    vectorizer.set_params(token_pattern=None)
    return vectorizer
matrices={}; sizes=[]; sims=[]; metrics=[]; preds=[]; splits=[]; models=[]
for name in ['ngrams','tfidf']:
    v=vec(name); matrices[name]=v.fit_transform(filtered); sp.save_npz(out/f'{name}.npz',matrices[name]); (out/f'{name}_vocabulary.json').write_text(json.dumps(v.vocabulary_,ensure_ascii=False),encoding='utf8')
def iter_representations():
    # Complete and export lexical experiments before loading semantic models.
    yield from matrices.items()
    if not args.full:
        return
    import torch
    from transformers import AutoTokenizer, AutoModel
    from huggingface_hub import hf_hub_download
    from safetensors import safe_open
    torch.manual_seed(42)
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    for name, checkpoint, revision in [('mBERT', profile['multilingual_checkpoint'], profile['multilingual_revision']), (local_rep, profile['language_checkpoint'], profile['language_revision'])]:
        # The original YouScan main branch has legacy pickle weights.
        # Use the Hugging Face safetensors conversion branch instead.
        print(f'Loading {name}: {checkpoint} ({revision}) on {device}', flush=True)
        tok = AutoTokenizer.from_pretrained(checkpoint, revision=revision)
        model, loading_info = AutoModel.from_pretrained(
            checkpoint, revision=revision, use_safetensors=True,
            output_loading_info=True,
        )
        missing = set(loading_info.get('missing_keys', []))
        mismatched = loading_info.get('mismatched_keys', [])
        errors = loading_info.get('error_msgs', [])
        restored_key = None
        resolved_revision = getattr(model.config, '_commit_hash', None)
        # The YouScan conversion may retain the tied MLM decoder weight rather
        # than the duplicate encoder input embedding. Never silently accept a
        # newly initialized input embedding. Restore only the exact saved tensor.
        embedding_keys = {'embeddings.word_embeddings.weight',
                          'roberta.embeddings.word_embeddings.weight'}
        if missing and missing.issubset(embedding_keys) and checkpoint == 'youscan/ukr-roberta-base' and revision == 'refs/pr/2':
            if not getattr(model.config, 'tie_word_embeddings', False):
                raise RuntimeError('Checkpoint does not declare tied word embeddings; cannot restore safely.')
            weight_path = hf_hub_download(checkpoint, 'model.safetensors', revision=revision)
            resolved_revision = pathlib.Path(weight_path).parent.name
            with safe_open(weight_path, framework='pt', device='cpu') as archive:
                candidates = ('roberta.embeddings.word_embeddings.weight',
                              'embeddings.word_embeddings.weight', 'lm_head.decoder.weight')
                restored_key = next((key for key in candidates if key in archive.keys()), None)
                if restored_key is None:
                    raise RuntimeError('No saved input embedding or tied decoder tensor found.')
                weight = archive.get_tensor(restored_key)
            destination = model.get_input_embeddings().weight
            if weight.shape != destination.shape or not torch.isfinite(weight).all().item():
                raise RuntimeError('Saved embedding has incorrect shape or nonfinite values.')
            with torch.no_grad():
                expected = weight.to(device=destination.device, dtype=destination.dtype)
                destination.copy_(expected)
                if not torch.equal(destination, expected):
                    raise RuntimeError('Restored embedding failed exact tensor comparison.')
            missing.clear()
            print(f'{name}: restored pretrained input embeddings from {restored_key}; tensor verified', flush=True)
        if missing or mismatched or errors:
            raise RuntimeError(f'{name}: incomplete pretrained model: missing={sorted(missing)}, mismatched={mismatched}, errors={errors}')
        print(f'{name}: pretrained loading checks passed', flush=True)
        model.to(device).eval()
        em = []
        with torch.inference_mode():
            for start in range(0, len(texts), 16):
                batch = tok(texts[start:start+16], padding=True, truncation=True, max_length=512, return_tensors='pt').to(device)
                h = model(**batch).last_hidden_state
                m = batch.attention_mask.unsqueeze(-1)
                em.append(((h*m).sum(1)/m.sum(1).clamp(min=1)).cpu().numpy())
                if start % 160 == 0 or start + 16 >= len(texts):
                    print(f'{name} embeddings: {min(start+16, len(texts))}/{len(texts)}', flush=True)
                del batch, h, m
        M = np.concatenate(em)
        if M.shape[0] != len(texts) or not np.isfinite(M).all():
            raise RuntimeError(f'{name}: invalid embedding matrix {M.shape}')
        np.save(out/f'{name}.npy', M)
        models.append({'representation': name, 'checkpoint': checkpoint, 'requested_revision': revision, 'pooling': 'attention-mask mean pooling', 'revision': resolved_revision, 'max_length': 512, 'use_safetensors': True, 'restored_embedding_key': restored_key, 'missing_keys_after_validation': sorted(missing), 'mismatched_keys': mismatched})
        (out/'model_loading_metadata.json').write_text(json.dumps(models, indent=2, ensure_ascii=False, default=json_default), encoding='utf8')
        del model, tok
        if device == 'cuda':
            torch.cuda.empty_cache()
        yield name, M
fig,axes=plt.subplots(1,3,figsize=(12,4))
for ax,dim in zip(axes,['OFF','TYPE','TARGET']):
    c=d.loc[d[dim]!='NA',dim].value_counts().sort_index(); ax.bar(c.index,c.values,color='#487b9e'); ax.bar_label(ax.containers[0]); ax.set_title(dim); ax.set_ylabel('Messages')
fig.suptitle('Experimental dataset – provisional hierarchical labels' if not args.profile else 'Experimental dataset – hierarchical labels'); fig.tight_layout(); fig.savefig(out/'figures/class_distribution.png',dpi=180); plt.close(fig)
def save_confusions():
    from sklearn.metrics import confusion_matrix
    cm_rows=[]
    for (rep,dim,clf),g in pd.DataFrame(preds).groupby(["representation","label","classifier"]):
        label_column = str(dim)
        values = d[label_column]
        labs = sorted(values[values.ne("NA")].unique().tolist())
        cm = confusion_matrix(g.true, g.predicted, labels=labs)
        for i,a in enumerate(labs):
            for j,b in enumerate(labs): cm_rows.append({"representation":rep,"label":dim,"classifier":clf,"true":a,"predicted":b,"count":int(cm[i,j])})
    save(pd.DataFrame(cm_rows),"confusion_matrices.csv")

for name,M in iter_representations():
    print('representation',name,M.shape,flush=True); sizes.append({'representation':name,'rows':M.shape[0],'dimensions':M.shape[1]}); C=cosine_similarity(M); o=np.flatnonzero(d.OFF.eq('O')); n=np.flatnonzero(d.OFF.eq('N')); allidx=np.arange(len(d))
    for label,i,j,same in [('O vs N',o,n,False),('Within O',o,o,True),('Within N',n,n,True),('Overall',allidx,allidx,True)]:
        arr=C[np.ix_(i,j)]; vals=arr[np.triu_indices(len(i),1)] if same else arr.ravel(); sims.append({'representation':name,'comparison':label,'pairs':len(vals),'mean_cosine':float(vals.mean())})
    save(pd.DataFrame(sizes),'representation_sizes.csv'); save(pd.DataFrame(sims),'cosine_similarity.csv')
    print(f'Generating t-SNE for {name}', flush=True)
    reduced=TruncatedSVD(n_components=min(50,M.shape[1]-1,M.shape[0]-1),random_state=42).fit_transform(M) if sp.issparse(M) else M
    coords=TSNE(n_components=2,perplexity=30,init='pca',learning_rate='auto',random_state=42).fit_transform(reduced); save(pd.DataFrame({'ID':d.ID,'x':coords[:,0],'y':coords[:,1]}),f'{name}_tsne_coordinates.csv')
    for dim in ['Source','OFF','TYPE','TARGET']:
        print(f'Saving {name} t-SNE by {dim}', flush=True)
        fig,ax=plt.subplots(figsize=(10,6)); mask=d[dim].ne('NA'); levels=sorted(d.loc[mask,dim].unique()); cmap=plt.get_cmap('turbo' if dim=='Source' else 'tab10',len(levels))
        for i,l in enumerate(levels):
            m=d[dim].eq(l); ax.scatter(coords[m,0],coords[m,1],s=11,alpha=.7,color=cmap(i),label=l,linewidths=0)
        ax.set(title=f'{name} | t-SNE by {dim} (n={mask.sum()})',xlabel='t-SNE 1',ylabel='t-SNE 2'); ax.legend(loc='center left',bbox_to_anchor=(1.01,.5),ncol=3 if dim=='Source' else 1,fontsize=6 if dim=='Source' else 9,frameon=False); fig.tight_layout(); fig.savefig(out/f'figures/{name}_tsne_{dim}.png',dpi=180); plt.close(fig)
    for dim in ['OFF','TYPE','TARGET']:
        ids=np.flatnonzero(d[dim].ne('NA')); lab=LabelEncoder(); y=lab.fit_transform(d.loc[ids,dim]); train,test=train_test_split(ids,test_size=.2,random_state=42,stratify=y); yt=lab.transform(d.loc[train,dim]); yv=lab.transform(d.loc[test,dim])
        if name in ['ngrams','tfidf']:
            v=vec(name); Xtr=v.fit_transform([filtered[i] for i in train]); Xte=v.transform([filtered[i] for i in test])
        else: Xtr=M[train]; Xte=M[test]
        for i in train: splits.append({'representation':name,'label':dim,'ID':d.ID[i],'split':'train'})
        for i in test: splits.append({'representation':name,'label':dim,'ID':d.ID[i],'split':'test'})
        for clf,model in [('RF',RandomForestClassifier(random_state=42,n_jobs=2)),('XGB',XGBClassifier(random_state=42,eval_metric='mlogloss',n_jobs=2))]:
            model.fit(Xtr,yt); pred=model.predict(Xte); pr,r,f1,_=precision_recall_fscore_support(yv,pred,average='macro',zero_division=0); metrics.append({'representation':name,'label':dim,'classifier':clf,'train_n':len(train),'test_n':len(test),'features':Xtr.shape[1],'accuracy':accuracy_score(yv,pred),'precision_macro':pr,'recall_macro':r,'f1_macro':f1,'majority_accuracy':float(np.mean(yv==Counter(np.asarray(yt).tolist()).most_common(1)[0][0]))})
            for i,truth,predicted in zip(test,lab.inverse_transform(yv),lab.inverse_transform(pred)): preds.append({'representation':name,'label':dim,'classifier':clf,'ID':d.ID[i],'true':truth,'predicted':predicted})
        print('finished',name,dim,flush=True); save(pd.DataFrame(metrics),'classification_metrics.csv'); save(pd.DataFrame(preds),'test_predictions.csv'); save(pd.DataFrame(splits),'splits.csv')
    save_confusions()
save(pd.DataFrame(sizes),'representation_sizes.csv'); save(pd.DataFrame(sims),'cosine_similarity.csv')
meta={'input_kind':input_kind,'archive_sha256':hashlib.sha256(input_path.read_bytes()).hexdigest() if input_kind=='zip' else None,'input_files':input_files,'input':args.annotation_path if input_kind!='labeled-csv' else 'labeled_csv','language':profile['language'],'language_profile':profile,'input_format':args.input_format,'script_sha256':hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),'original_rows':len(x),'eligible_rows':len(d),'exclusions':x.Exclusion.value_counts().to_dict(),'source_count':d.Source.nunique(),'label_counts':{q:d[q].value_counts().to_dict() for q in ['OFF','TYPE','TARGET']},'high_priority_review':int((x.Review_priority=='HIGH').sum()),'tokenizer':tokenizer_name,'models':models,'seed':42,'versions':{'spacy':version('spacy'),'sklearn':version('scikit-learn'),'xgboost':version('xgboost')},'provenance':status,'limitations':('Existing archive provenance conflicts with earlier documentation. TYPE/TARGET derived programmatically unless reviewed CSV supplied. ' if not args.profile else 'User-supplied label provenance requires supporting records. ')+'Source/date invalid rows and uncertain labels excluded; normalized duplicates removed; near duplicates and thread/source dependence not controlled. Full-corpus vectorizers for descriptive analysis, train-only for classification.'}; (out/'run_manifest.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False,default=json_default),encoding='utf8'); print('DONE',flush=True)

