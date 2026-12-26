"""Validate one complete private classification export and generate public aggregates.

Run from any directory. No training, network access or non-standard dependencies.
Default is a dry run; --write updates only the known public files.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PUBLIC = Path('research/evaluation/classification')
REPS = ('ngrams', 'tfidf', 'mBERT', 'UkrBERT')
LABELS = {'OFF': ('N', 'O'), 'TYPE': ('TIN', 'UNT'), 'TARGET': ('GRP', 'IND', 'OTH')}
CLFS = ('RF', 'XGB')
NAMES = {'ngrams': 'N-grams', 'tfidf': 'TF-IDF', 'mBERT': 'mBERT', 'UkrBERT': 'UkrBERT', 'LanguageBERT': 'LanguageBERT'}
CLASSIFIERS = {'RF': 'Random Forest', 'XGB': 'XGBoost'}
CONFIGS = {(r, l, c) for r in REPS for l in LABELS for c in CLFS}
COMPARISONS = ('O vs N', 'Within O', 'Within N', 'Overall')
METRICS = ('accuracy', 'precision_macro', 'recall_macro', 'f1_macro', 'majority_accuracy')
STAT_FIELDS = ('sentences', 'words', 'characters', 'unique_words')
SCHEMAS = {
    'classification_metrics.csv': ['representation', 'label', 'classifier', 'train_n', 'test_n', 'features', *METRICS],
    'confusion_matrices.csv': ['representation', 'label', 'classifier', 'true', 'predicted', 'count'],
    'cosine_similarity.csv': ['representation', 'comparison', 'pairs', 'mean_cosine'],
    'representation_sizes.csv': ['representation', 'rows', 'dimensions'],
    'group_statistics.csv': ['dimension', 'value', 'n', *(f'{c}_{op}' for c in STAT_FIELDS for op in ('min', 'max', 'mean'))],
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_csv(path, fields=None):
    with path.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        require(reader.fieldnames is not None, f'{path.name}: missing header')
        require(len(reader.fieldnames) == len(set(reader.fieldnames)), f'{path.name}: duplicate headers')
        if fields is not None:
            require(set(fields) == set(reader.fieldnames), f'{path.name}: unexpected schema')
        rows = list(reader)
        require(all(None not in row and None not in row.values() for row in rows), f'{path.name}: malformed CSV rows')
    return rows


def json_read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def key(row):
    return row['representation'], row['label'], row['classifier']


def unique(rows, fn, description):
    result = {}
    for row in rows:
        k = fn(row)
        require(k not in result, f'{description}: duplicate key')
        result[k] = row
    return result


def integer(value):
    n = int(value)
    require(n >= 0, 'negative count')
    return n


def number(value, lo=0, hi=None):
    n = float(value)
    require(math.isfinite(n) and n >= lo and (hi is None or n <= hi), 'invalid numerical value')
    return n


def close(actual, expected, description):
    require(math.isclose(float(actual), expected, rel_tol=1e-7, abs_tol=1e-9), f'{description}: inconsistent values')


def scores(cells, labels):
    n = sum(cells.values())
    require(n > 0, 'empty test partition')
    ps, rs, fs = [], [], []
    for lab in labels:
        tp = cells[lab, lab]
        pred = sum(cells[t, lab] for t in labels)
        actual = sum(cells[lab, p] for p in labels)
        require(actual > 0, 'test partition lacks a required class')
        p = tp / pred if pred else 0.0
        r = tp / actual
        ps.append(p); rs.append(r); fs.append(2*p*r/(p+r) if p+r else 0.0)
    return dict(zip(METRICS[:4], [sum(cells[l, l] for l in labels)/n,
                                sum(ps)/len(ps), sum(rs)/len(rs), sum(fs)/len(fs)]))


def csv_bytes(rows, fields):
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=fields, lineterminator='\n', extrasaction='ignore')
    writer.writeheader(); writer.writerows(rows)
    return stream.getvalue().encode('utf-8')


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n').encode('utf-8')


def safe_token(value, name, optional=False):
    if value is None and optional:
        return None
    require(isinstance(value, str) and bool(re.fullmatch(r'[A-Za-z0-9_./+:-]{1,160}', value)), f'invalid {name}')
    return value


def validate_run(run):
    manifest = json_read(run / 'run_manifest.json')
    require(manifest['seed'] == 42, 'expected seed 42 for this experiment protocol')
    generic=manifest.get('input_format')=='labeled-csv'
    if generic:
        profile=manifest['language_profile']
        require(set(profile)=={'language','spacy_language','spacy_model','multilingual_checkpoint','multilingual_revision','language_checkpoint','language_revision'},'invalid language profile')
        profile={k:safe_token(v,k) for k,v in profile.items()}
        language=profile['language']
        require(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9-]{0,39}',language) is not None,'language must be a short code')
        require(manifest['language']==language and manifest['tokenizer']==profile['spacy_model'],'trained profile spaCy model required')
        reps=('ngrams','tfidf','mBERT','LanguageBERT')
    else:
        require(manifest.get('language','uk')=='uk' and manifest['tokenizer']=='uk_core_news_sm','trained Ukrainian spaCy model required for historical snapshot')
        reps=REPS
    configs={(r,l,c) for r in reps for l in LABELS for c in CLFS}
    models = manifest['models']
    require(models == json_read(run / 'model_loading_metadata.json'), 'model metadata does not match manifest')
    require(len(models) == 2 and {m['representation'] for m in models} == set(reps[2:]), 'both semantic models required')
    public_models = []
    for m in models:
        if generic:
            prefix='multilingual' if m['representation']=='mBERT' else 'language'
            require(m['checkpoint']==profile[prefix+'_checkpoint'] and m['requested_revision']==profile[prefix+'_revision'],'checkpoint differs from language profile')
        require(m['use_safetensors'] is True and m['missing_keys_after_validation'] == [] and m['mismatched_keys'] == [], 'unverified model weights')
        require(m['pooling'] == 'attention-mask mean pooling', 'unexpected pooling method')
        public_models.append({k: (safe_token(m[k], k, optional=True) if k in {'representation', 'checkpoint', 'requested_revision', 'revision', 'restored_embedding_key'} else m[k]) for k in ('representation', 'checkpoint', 'requested_revision', 'pooling', 'revision', 'max_length', 'use_safetensors', 'restored_embedding_key', 'missing_keys_after_validation', 'mismatched_keys')})
        require(integer(m['max_length']) > 0, 'invalid max_length')
    datasets = read_csv(run / 'dataset_experimental.csv')
    data = unique(datasets, lambda r: r['ID'], 'experimental dataset')
    n = len(data)
    require(n > 0 and n == manifest['eligible_rows'], 'dataset size mismatch')
    for row in datasets:
        require(row['OFF'] in LABELS['OFF'], 'invalid OFF label')
        require(row['TYPE'] in LABELS['TYPE'] if row['OFF'] == 'O' else row['TYPE'] == 'NA', 'invalid TYPE hierarchy')
        require(row['TARGET'] in LABELS['TARGET'] if row['TYPE'] == 'TIN' else row['TARGET'] == 'NA', 'invalid TARGET hierarchy')
    counts = {l: dict(Counter(row[l] for row in datasets)) for l in LABELS}
    require(counts == manifest['label_counts'], 'manifest label counts disagree with dataset')
    source_count = len({r['Source'] for r in datasets})
    require(source_count == manifest['source_count'], 'source count mismatch')
    review = unique(read_csv(run / 'dataset_review.csv'), lambda r: r['ID'], 'review dataset')
    require(len(review) == manifest['original_rows'] and {i for i,r in review.items() if not r['Exclusion']} == set(data), 'review/exclusion mismatch')
    require(all(all(row[k] == review[i][k] for k in (*LABELS, 'Source', 'Text', 'Date')) for i,row in data.items()), 'experimental records disagree with review dataset')
    exclusions = dict(Counter(r['Exclusion'] for r in review.values()))
    require(exclusions == manifest['exclusions'], 'manifest exclusion counts disagree')
    require(set(exclusions) <= {'', 'Invalid source/date', 'Uncertain OFF', 'Empty text', 'Duplicate normalized text'}, 'unknown exclusion reason')
    raw = {name: read_csv(run/name, fields) for name,fields in SCHEMAS.items()}
    metrics = unique(raw['classification_metrics.csv'], key, 'metrics')
    require(set(metrics) == configs, 'expected all 24 unique classifier configurations')
    sizes = unique(raw['representation_sizes.csv'], lambda r:r['representation'], 'representation sizes')
    require(set(sizes) == set(reps), 'expected four representations')
    for row in sizes.values():
        require(integer(row['rows']) == n and integer(row['dimensions']) > 0, 'invalid matrix dimensions')
    splits = defaultdict(dict)
    for row in read_csv(run/'splits.csv', ['representation','label','ID','split']):
        k = row['representation'],row['label']; i=row['ID']
        require(k[0] in reps and k[1] in LABELS and i in data and data[i][k[1]] in LABELS[k[1]], 'invalid split row')
        require(row['split'] in {'train','test'} and i not in splits[k], 'invalid or duplicate split assignment')
        splits[k][i] = row['split']
    require(set(splits) == {(r,l) for r in reps for l in LABELS}, 'missing splits')
    for (r,l), split in splits.items():
        eligible = {i for i,row in data.items() if row[l] in LABELS[l]}
        require(set(split) == eligible, 'split does not cover eligible rows')
        require(split == splits['ngrams',l], 'representations have different partitions')
        require(sum(v=='test' for v in split.values()) == math.ceil(.2*len(eligible)), 'unexpected test size')
    predictions = defaultdict(dict)
    for row in read_csv(run/'test_predictions.csv', ['representation','label','classifier','ID','true','predicted']):
        k=key(row); i=row['ID']
        require(k in configs and i in data and splits[k[:2]].get(i)=='test', 'prediction is outside test partition')
        require(row['true']==data[i][k[1]] and row['predicted'] in LABELS[k[1]] and i not in predictions[k], 'invalid or duplicate prediction')
        predictions[k][i]=(row['true'],row['predicted'])
    require(set(predictions)==configs, 'missing predictions')
    expected_cells = {}
    for k in sorted(configs):
        r,l,c=k; split=splits[r,l]; row=metrics[k]; labels=LABELS[l]
        test_ids={i for i,v in split.items() if v=='test'}; train_ids=set(split)-test_ids
        require(set(predictions[k])==test_ids, 'predictions do not cover test partition')
        require(integer(row['train_n'])==len(train_ids) and integer(row['test_n'])==len(test_ids), 'metric split sizes disagree')
        require(0 < integer(row['features']) <= integer(sizes[r]['dimensions']), 'invalid classifier feature count')
        require(r not in set(reps[2:]) or integer(row['features']) == integer(sizes[r]['dimensions']), 'semantic feature dimension mismatch')
        cells=Counter(predictions[k].values())
        for a in labels:
            for b in labels: expected_cells[(*k,a,b)] = cells[a,b]
        for field, val in scores(cells, labels).items(): close(number(row[field],0,1),val,field)
        train_counts=Counter(data[i][l] for i in train_ids)
        require(set(train_counts)==set(labels), 'training partition lacks a class')
        majority=max(train_counts.values())
        # If training class counts tie, accept either tied class (runner's tie break may differ).
        baselines=[sum(data[i][l]==a for i in test_ids)/len(test_ids) for a,v in train_counts.items() if v==majority]
        require(any(math.isclose(number(row['majority_accuracy'],0,1),v,abs_tol=1e-9) for v in baselines),'majority accuracy mismatch')
    cells=unique(raw['confusion_matrices.csv'], lambda r:(*key(r),r['true'],r['predicted']),'confusion cells')
    require({k:integer(v['count']) for k,v in cells.items()}==expected_cells,'confusion cells disagree with predictions')
    sims=unique(raw['cosine_similarity.csv'], lambda r:(r['representation'],r['comparison']),'similarities')
    require(set(sims)=={(r,c) for r in reps for c in COMPARISONS}, 'expected 16 similarity scores')
    o=counts['OFF']['O']; neg=counts['OFF']['N']
    pairs={'O vs N':o*neg,'Within O':math.comb(o,2),'Within N':math.comb(neg,2),'Overall':math.comb(n,2)}
    for r in reps:
        for c in COMPARISONS:
            row=sims[r,c]; require(integer(row['pairs'])==pairs[c] and pairs[c]>0,'similarity pair count mismatch'); number(row['mean_cosine'],-1,1)
        close(sims[r,'Overall']['mean_cosine'],sum(float(sims[r,c]['mean_cosine'])*pairs[c] for c in COMPARISONS[:3])/pairs['Overall'],'overall similarity')
    # Recalculate every group statistic from per-message counts; publish only label-level rows.
    texts=unique(read_csv(run/'text_statistics.csv'),lambda r:r['ID'],'text statistics')
    require(set(texts)==set(data),'text statistics IDs disagree')
    grouped=defaultdict(list)
    for i,row in texts.items():
        require(all(row[k]==data[i][k] for k in (*LABELS,'Source')),'text statistics labels disagree')
        vals={f:integer(row[f]) for f in STAT_FIELDS}
        require(vals['unique_words']<=vals['words'] and vals['characters']==len(data[i]['Text']),'invalid text counts')
        grouped['All','All'].append(vals); grouped['Source',row['Source']].append(vals)
        for l in LABELS:
            if row[l]!='NA': grouped[l,row[l]].append(vals)
    stat_rows=unique(raw['group_statistics.csv'],lambda r:(r['dimension'],r['value']),'group statistics')
    require(set(stat_rows)==set(grouped),'group statistics coverage mismatch')
    for k,group in grouped.items():
        row=stat_rows[k]; require(integer(row['n'])==len(group),'group size mismatch')
        for f in STAT_FIELDS:
            v=[g[f] for g in group]
            require(integer(row[f+'_min'])==min(v) and integer(row[f+'_max'])==max(v),'group min/max mismatch'); close(row[f+'_mean'],sum(v)/len(v),'group mean')
    figures=['class_distribution.png',*(f'{r}_tsne_{d}.png' for r in reps for d in ('Source',*LABELS))]
    for name in figures:
        require((run/'figures'/name).read_bytes()[:8]==b'\x89PNG\r\n\x1a\n',f'missing or invalid PNG: {name}')
    # Do not copy source IDs, individual predictions, free-text notes, private paths or raw figures.
    # Preserve the known provenance state, not arbitrary strings from the private archive.
    provenance=manifest['provenance']
    known={'Archived OFF; provisional TYPE/TARGET mapping; provenance not independently verified', 'Labels supplied in reviewed CSV; provenance requires supporting records','User-supplied hierarchical labels; provenance requires supporting records'}
    require(provenance in known,'unrecognized reference-label provenance; review before publishing')
    versions={k:safe_token(manifest['versions'][k],k) for k in ('spacy','sklearn','xgboost')}
    summary={'original_rows':len(review),'eligible_rows':n,'exclusions':exclusions,'source_count':source_count,'label_counts':counts,
             'high_priority_review':integer(manifest['high_priority_review']),'tokenizer':manifest['tokenizer'],'models':public_models,'seed':42,'versions':versions,'provenance':provenance,
             'limitations':'Reference-label provenance requires verification. Source/date and uncertainty exclusions and normalized duplicate removal apply; near duplicates and thread/source dependence are not controlled. Full-corpus vectorizers for descriptive analysis, train-only for classification.',
             'annotation_review':('No reviewed CSV supplied; provenance and hierarchical labels require verification.' if provenance.startswith('Archived') else ('User-supplied labels; provenance requires supporting records.' if provenance.startswith('User-supplied') else 'Reviewed CSV supplied; independent review and provenance require supporting records.')),
             'input_manifest_sha256':digest(run/'run_manifest.json'),'validated_aggregate_sha256':{k:digest(run/k) for k in SCHEMAS},
             'prediction_rows':sum(len(p) for p in predictions.values()),'figures_verified':len(figures),
             'script_sha256':manifest.get('script_sha256'), 'script_hash_status':'Recorded by the input run manifest' if manifest.get('script_sha256') else 'Not recorded by this historical run'}
    if summary['script_sha256'] is not None: require(re.fullmatch('[0-9a-f]{64}',summary['script_sha256']) is not None,'invalid script hash')
    if generic: summary.update(language=language, language_profile=profile, input_format='labeled-csv')
    public={PUBLIC/name:csv_bytes(raw[name],SCHEMAS[name]) for name in SCHEMAS if name!='group_statistics.csv'}
    public[PUBLIC/'label_statistics.csv']=csv_bytes([row for row in raw['group_statistics.csv'] if row['dimension']!='Source'],SCHEMAS['group_statistics.csv'])
    return summary, public, metrics, sizes, splits


def table(metrics, expanded=False, reps=REPS):
    lines=['| Task | Representation | Classifier | Accuracy | Macro-F1 |','|---|---|---|---:|---:|']
    for l in LABELS:
        # A deterministic tie-break; scores are ranked before rounding.
        row=max((metrics[r,l,c] for r in reps for c in CLFS),key=lambda x:float(x['f1_macro']))
        c=CLASSIFIERS[row['classifier']] if expanded else row['classifier']
        lines.append(f"| {l} | {NAMES[row['representation']]} | {c} | {float(row['accuracy']):.4f} | {float(row['f1_macro']):.4f} |")
    return '\n'.join(lines)


def block(path, name, content):
    text=path.read_text(encoding='utf-8')
    start=f'<!-- BEGIN GENERATED: {name} -->'; end=f'<!-- END GENERATED: {name} -->'
    require(text.count(start)==text.count(end)==1 and text.index(start)<text.index(end),f'{path.name}: missing or duplicate generated markers')
    a,b=text.split(start); _,c=b.split(end)
    return (a+start+'\n'+content.strip()+'\n'+end+c).encode('utf-8')


def class_svg(counts):
    lines=['<svg xmlns="http://www.w3.org/2000/svg" width="720" height="340" viewBox="0 0 720 340" role="img" aria-label="Hierarchical class distribution">','<rect width="720" height="340" fill="white"/>','<g font-family="Arial, sans-serif" font-size="15" fill="#243447">']
    top=28
    for l,labels in LABELS.items():
        lines.append(f'<text x="16" y="{top}" font-weight="bold">{l}</text>')
        total=sum(counts[l][a] for a in labels); x=112
        for i,a in enumerate(labels):
            count=counts[l][a]; w=500*count/total; color=('#365b82','#7399b9','#b9c9d9')[i]
            lines.append(f'<rect x="{x:.3f}" y="{top-19}" width="{w:.3f}" height="24" fill="{color}"/>'); x+=w
        lines.append(f'<text x="16" y="{top+29}">'+ '   ·   '.join(f'{a}: {counts[l][a]:,}' for a in labels)+'</text>'); top+=105
    lines.extend(['</g>','</svg>']); return ('\n'.join(lines)+'\n').encode()


def generate(run, run_id, root=ROOT):
    summary, public, metrics, sizes, splits=validate_run(run)
    summary['source_run']=safe_token(run_id,'run ID')
    require(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,95}',run_id) is not None,'run ID must be a simple non-private identifier')
    c=summary['label_counts']; n=summary['eligible_rows']; sources=summary['source_count']; generic=summary.get('input_format')=='labeled-csv'; reps=('ngrams','tfidf','mBERT','LanguageBERT') if generic else REPS; tab=table(metrics,True,reps)
    detail=f"{n:,} eligible messages from {sources:,} pseudonymized sources: {c['OFF']['O']:,} O and {c['OFF']['N']:,} N. TYPE: {c['TYPE']['TIN']:,} TIN / {c['TYPE']['UNT']:,} UNT. TARGET: {c['TARGET']['IND']:,} IND / {c['TARGET']['GRP']:,} GRP / {c['TARGET']['OTH']:,} OTH."
    dimensions=', '.join(f"{NAMES[r]} ({int(sizes[r]['dimensions']):,})" for r in reps)
    test_sizes=', '.join(f"{l}: {sum(v=='test' for v in splits['ngrams',l].values()):,}" for l in LABELS)
    label_note=summary['annotation_review']
    public[PUBLIC/'run_summary.json']=json_bytes(summary)
    public[PUBLIC/'figures/class_distribution.svg']=class_svg(c)
    if generic:
        # Never overwrite the Ukrainian case study with a different dataset/profile.
        destination=Path('research/case_studies')/summary['language']/run_id
        public[PUBLIC/'README.md']=(f"# Classification results — {summary['language']}\n\nSelected run: `{run_id}`. {detail}\n\n{label_note}\n\nRepresentations: {dimensions}. Test sizes: {test_sizes}.\n\n![Class distribution](figures/class_distribution.svg)\n\n{tab}\n\nSingle stratified 80/20 holdout; macro-averaged scores. See `run_summary.json` for the language profile and model metadata.\n").encode('utf-8')
        return {destination/path.relative_to(PUBLIC):data for path,data in public.items()},summary
    # Historical lexicon/taxonomy figures are separate published snapshots, not inferred from a classification run.
    intro=f"""Selected classification run: `{run_id}`.

| Classification resource | Scope |
|---|---:|
| Eligible messages | {n:,} |
| Pseudonymized sources | {sources:,} |
| Classifier configurations | {len(metrics)} |
| t-SNE figures | {summary['figures_verified']-1} |

Best observed **macro-F1** on stratified 80/20 test partitions (seed {summary['seed']}):

{tab}

{label_note}"""
    public[Path('README.md')]=block(root/'README.md','classification',intro)
    public[Path('research/RESEARCH_RESULTS_SUMMARY.md')]=block(root/'research/RESEARCH_RESULTS_SUMMARY.md','classification',f"""## Comparative classification (selected completed run)

Run: `{run_id}`. {detail}

Four representations: {dimensions}. The run produced {summary['figures_verified']-1} t-SNE charts, 16 cosine-similarity summaries and {len(metrics)} classifier results using stratified 80/20 splits (seed {summary['seed']}).

{tab}

{label_note} These are development-sample results, not population estimates. See [aggregate results](evaluation/classification/README.md) and the [classification guide](../analysis/classification/README.md).""")
    public[PUBLIC/'README.md']=block(root/PUBLIC/'README.md','classification',f"""Text-free aggregate snapshot of selected completed run `{run_id}`.

## Dataset and design

{detail} {label_note}

![Class counts for the three label dimensions](figures/class_distribution.svg)

Representations: {dimensions}. Test sizes: {test_sizes}. The 24 RF/XGB configurations use stratified 80/20 splits (seed {summary['seed']}); metrics are sample accuracy and macro precision, recall and F1. See [the full experimental guide](../../../analysis/classification/README.md).

## Best observed configurations

{tab}

Scores describe a single holdout split. Compare macro-F1 and the majority-class baseline in the CSV, rather than accuracy alone. UA-OFF-500 is a separate offensive-only subset of the original validation pool.""")
    return public, summary


def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--run-dir',type=Path,required=True); p.add_argument('--run-id',help='Non-private identifier (default: folder name)'); mode=p.add_mutually_exclusive_group(); mode.add_argument('--write',action='store_true'); mode.add_argument('--check',action='store_true',help='Fail if public files differ from generated files')
    args=p.parse_args(); run=args.run_dir.resolve()
    try:
        require(run.is_dir(),'select an extracted, completed run folder')
        outputs, summary=generate(run,args.run_id or run.name)
        changed=[name for name,data in outputs.items() if not (ROOT/name).is_file() or (ROOT/name).read_bytes().replace(b'\r\n', b'\n')!=data]
        print(f"Validated {summary['eligible_rows']} messages, {summary['prediction_rows']} predictions, 24 classifier configurations, 16 similarity rows, 17 figures.")
        print(f"Selected run: {summary['source_run']}; {len(changed)} public files differ.")
        for name in changed: print(' ',name.as_posix())
        if args.check: return int(bool(changed))
        if args.write:
            for name in changed:
                path=ROOT/name; path.parent.mkdir(parents=True,exist_ok=True); tmp=path.with_name(path.name+'.tmp'); tmp.write_bytes(outputs[name]); tmp.replace(path)
            print('Public snapshot updated. Review git diff before committing; nothing was pushed.')
        else: print('Dry run only. Add --write to publish locally.')
        return 0
    except (OSError,ValueError,KeyError,TypeError) as e:
        print(f'Publication rejected: {e}',file=sys.stderr); return 1


if __name__=='__main__':
    raise SystemExit(main())
