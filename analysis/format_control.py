"""Format-control analysis for the reviewer response.

Compares the zero-shot conditions produced by
pipeline/scripts/run_review_experiments.py (json_free, json_constrained, yaml)
with one format-neutral scorer, so differences between conditions reflect the
output format rather than the metric:

  format-bound   parse_ok (response parses into a top-level mapping), truncation
  content        omission (gold scalar paths absent), unsupported paths (output
                 paths absent from gold), wrong values, exact gold match

Content metrics are strict gold-match proxies, not human judgements.

Usage:
  python -m analysis.format_control
  python -m analysis.format_control --review-dir pipeline/outputs_review --out reports/review_response/results
"""
import argparse
import datetime as dt
import json
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from scripts.Error_detector import extract_json_candidate
from scripts.gold_json_analysis import scalar_paths
from scripts.opportunity_metrics import schema_errors, strict_parse

ROOT = Path(__file__).resolve().parents[1]
DATASETS = ['ARQA', 'DeepJSONEval', 'SchemaToJSON']
CONDITIONS = ['archive_zero_shot', 'json_free', 'json_constrained', 'yaml']
CONTRASTS = [('json_free', 'json_constrained'), ('json_free', 'yaml')]
CONTENT = ['omission_rate', 'unsupported_path_rate', 'wrong_value_rate', 'exact_match']
FENCE = re.compile(r'^\s*```[A-Za-z]*\s*\n?|\n?\s*```\s*$')
TOP_LEVEL_KEY = re.compile(r'^["\']?[A-Za-z_][^:\n]*["\']?:(\s|$)')


def load_yaml_mapping(text):
    try:
        value = yaml.safe_load(text)
    except Exception:
        return False, None
    return (True, value) if isinstance(value, dict) else (False, None)


def extract_yaml_candidate(raw):
    """Fences, document markers, and leading prose are removed; nothing else."""
    lines = FENCE.sub('', raw.strip()).splitlines()
    lines = [line for line in lines if line.strip() not in ('---', '...')]
    start = next((i for i, line in enumerate(lines) if TOP_LEVEL_KEY.match(line)), 0)
    return '\n'.join(lines[start:])


def parse_response(raw, condition):
    """Return (raw_parse_ok, parse_ok, value); both require a top-level mapping."""
    if not isinstance(raw, str) or not raw.strip():
        return False, False, None
    if condition == 'yaml':
        raw_ok, value = load_yaml_mapping(raw)
        if raw_ok:
            return True, True, value
        ok, value = load_yaml_mapping(extract_yaml_candidate(raw))
        return False, ok, value
    raw_ok, value = strict_parse(raw.strip())
    if raw_ok and isinstance(value, dict):
        return True, True, value
    candidate = extract_json_candidate(raw)[0]
    ok, value = strict_parse(candidate) if candidate else (False, None)
    return False, bool(ok and isinstance(value, dict)), value if isinstance(value, dict) else None


def jsonable(value):
    """YAML-only types (dates, non-string keys) become their JSON spelling."""
    if isinstance(value, dict):
        return {k if isinstance(k, str) else str(jsonable(k)): jsonable(v) for k, v in value.items()}
    if isinstance(value, list):
        return [jsonable(v) for v in value]
    if isinstance(value, (dt.date, dt.datetime)):
        return value.isoformat()
    return value


def canonical(value):
    """Format-neutral scalars: numbers compare numerically, strings trimmed."""
    if isinstance(value, dict):
        return {k: canonical(v) for k, v in value.items()}
    if isinstance(value, list):
        return [canonical(v) for v in value]
    if isinstance(value, bool) or value is None:
        return value
    if isinstance(value, int):
        # 20 and 20.0 compare equal. Integers past the float range stay integers:
        # float() raises, and mapping them to infinity would equate distinct values.
        try:
            return float(value)
        except OverflowError:
            return value
    if isinstance(value, float):
        return value
    if isinstance(value, str):
        return value.strip()
    return str(value)


def expand_records(dataset, value):
    """SchemaToJSON JSON answers serialize each record as a string; YAML ones do not."""
    failures = 0
    if dataset == 'SchemaToJSON' and isinstance(value, dict) and isinstance(value.get('cell_record'), list):
        records = []
        for record in value['cell_record']:
            if isinstance(record, str):
                ok, decoded = strict_parse(record)
                failures += not ok
                record = decoded if ok else record
            records.append(record)
        value = {**value, 'cell_record': records}
    return value, failures


def record_pairs(value):
    if not isinstance(value, dict):
        return []
    coords, records = value.get('cell_index'), value.get('cell_record')
    if not isinstance(coords, list) or not isinstance(records, list):
        return []
    return [json.dumps([c, r], sort_keys=True) for c, r in zip(coords, records)]


def score(dataset, condition, raw, gold_raw, schema=None, *, unwrap_root=False):
    raw_ok, ok, value = parse_response(raw, condition)
    gold_ok, gold = strict_parse(gold_raw) if isinstance(gold_raw, str) else (False, None)
    row = dict(raw_parse_ok=raw_ok, parse_ok=ok, gold_ok=gold_ok, schema_valid=np.nan,
               record_decode_failures=np.nan, record_match_rate=np.nan,
               omission_rate=np.nan, unsupported_path_rate=np.nan, wrong_value_rate=np.nan,
               exact_match=np.nan, n_gold_paths=np.nan)
    row.update(root_wrapped=np.nan, root_wrap_matches_title=np.nan)
    if ok and gold_ok and isinstance(gold, dict):
        value = jsonable(value)
        wrapper = None
        if len(value) == 1:
            key, inner = next(iter(value.items()))
            if key not in gold and isinstance(inner, dict) and inner.keys() & gold.keys():
                wrapper = key
        row['root_wrapped'] = float(wrapper is not None)
        if dataset == 'DeepJSONEval' and isinstance(schema, dict):
            row['root_wrap_matches_title'] = float(wrapper is not None and wrapper == schema.get('title'))
        if unwrap_root and wrapper is not None:
            value = value[wrapper]
    if dataset == 'DeepJSONEval' and ok and schema is not None:
        errors, _ = schema_errors(jsonable(value), schema)
        row['schema_valid'] = float(not errors) if errors is not None else np.nan
    if not (ok and gold_ok):
        row['exact_match_unconditional'] = 0.0 if gold_ok else np.nan
        return row
    output, failures = expand_records(dataset, jsonable(value))
    gold, _ = expand_records(dataset, gold)
    output, gold = canonical(output), canonical(gold)
    expected, actual = scalar_paths(gold), scalar_paths(output)
    missing = sum(p not in actual for p in expected)
    wrong = sum(p in actual and actual[p] != v for p, v in expected.items())
    extra = sum(p not in expected for p in actual)
    exact = output == gold
    if dataset == 'SchemaToJSON':
        row['record_decode_failures'] = failures
        want, have = Counter(record_pairs(gold)), Counter(record_pairs(output))
        if want:
            row['record_match_rate'] = sum((want & have).values()) / sum(want.values())
        exact = bool(want) and want == have
    row.update(n_gold_paths=len(expected),
               omission_rate=missing / len(expected) if expected else np.nan,
               wrong_value_rate=wrong / len(expected) if expected else np.nan,
               unsupported_path_rate=extra / len(actual) if actual else 0.0,
               exact_match=float(exact), exact_match_unconditional=float(exact))
    return row


def latest_records(path):
    latest = {}
    with open(path, encoding='utf-8') as handle:
        for line in handle:
            if line.strip():
                item = json.loads(line)
                latest[item['row_id']] = item
    return list(latest.values())


def deepjson_schemas():
    sys.path.insert(0, str(ROOT / 'pipeline'))
    from src.datasets import load_deepjson_dataset
    return {r['row_id']: json.loads(r['prompt_fields']['schema'])
            for r in load_deepjson_dataset(str(ROOT / 'data' / 'DeepJSONEval.csv'))}


def collect(review_dir, archive_dir):
    records = []
    for responses in sorted(Path(review_dir).glob('*/responses.jsonl')):
        records.extend(latest_records(responses))
    if not records:
        raise SystemExit(f'No review responses under {review_dir}')
    models = {r['model'] for r in records}
    for manifest_path in sorted(Path(archive_dir).glob('*/manifest.json')):
        manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
        if manifest.get('method') != 'zero_shot' or manifest.get('model') not in models:
            continue
        for item in latest_records(manifest_path.parent / 'responses.jsonl'):
            records.append({**item, 'model': manifest['model'], 'dataset': manifest['dataset'],
                            'method': 'archive_zero_shot'})
    return records


def score_all(records, *, unwrap_root=False):
    schemas = deepjson_schemas()
    rows = []
    for r in records:
        base = dict(dataset=r['dataset'], model=r['model'], condition=r['method'], row_id=str(r['row_id']),
                    generated=r.get('error') is None and r.get('raw_response') is not None,
                    truncated=float(r.get('finish_reason') == 'length') if 'finish_reason' in r else np.nan,
                    constraint=r.get('constraint'), raw_response=r.get('raw_response'))
        base.update(score(r['dataset'], r['method'], r.get('raw_response'), r.get('gold_json_raw'),
                          schemas.get(str(r['row_id'])) if r['dataset'] == 'DeepJSONEval' else None,
                          unwrap_root=unwrap_root))
        rows.append(base)
    return pd.DataFrame(rows).drop_duplicates(['dataset', 'model', 'condition', 'row_id'], keep='last')


SUMMARY = ['raw_parse_ok', 'parse_ok', 'truncated', 'exact_match_unconditional', 'schema_valid',
           'omission_rate', 'unsupported_path_rate', 'wrong_value_rate', 'exact_match',
           'record_match_rate', 'record_decode_failures', 'root_wrapped', 'root_wrap_matches_title']

JOINTLY_PARSED = set(CONTENT) | {'schema_valid', 'root_wrapped'}


def by_condition(frame):
    pooled = frame.assign(model='ALL')
    data = pd.concat([frame, pooled])
    for column in SUMMARY:
        data[column] = pd.to_numeric(data[column], errors='coerce')
    table = data.groupby(['dataset', 'model', 'condition'])[SUMMARY].mean()
    table.insert(0, 'n_rows', data.groupby(['dataset', 'model', 'condition']).size())
    return table.reset_index()


def bootstrap(deltas, clusters, n=2000, seed=42):
    frame = pd.DataFrame({'delta': deltas, 'cluster': clusters}).dropna()
    if frame.empty:
        return dict(n_pairs=0, difference=np.nan, ci_low=np.nan, ci_high=np.nan)
    per_input = frame.groupby('cluster').delta.agg(['sum', 'size'])
    totals = per_input['sum'].to_numpy()
    counts = per_input['size'].to_numpy()
    rng = np.random.default_rng(seed)
    means = np.empty(n)
    for index in range(n):
        sampled_inputs = rng.integers(len(per_input), size=len(per_input))
        means[index] = totals[sampled_inputs].sum() / counts[sampled_inputs].sum()
    low, high = np.quantile(means, [.025, .975])
    return dict(n_pairs=len(frame), difference=frame.delta.mean(), ci_low=low, ci_high=high)


def contrasts(frame, n_boot=2000):
    """Paired by input; content metrics use only inputs parsed in both conditions."""
    out = []
    metrics = ['parse_ok', 'exact_match_unconditional', 'schema_valid', 'root_wrapped', *CONTENT]
    for dataset in DATASETS:
        sub = frame[frame.dataset == dataset]
        for model in sorted(sub.model.unique()) + ['ALL']:
            part = sub if model == 'ALL' else sub[sub.model == model]
            for base, other in CONTRASTS:
                a = part[part.condition == base].set_index(['model', 'row_id'])
                b = part[part.condition == other].set_index(['model', 'row_id'])
                joint = a.join(b, lsuffix='_a', rsuffix='_b', how='inner')
                if joint.empty:
                    continue
                both_parsed = joint.parse_ok_a.astype(bool) & joint.parse_ok_b.astype(bool)
                for metric in metrics:
                    if metric == 'schema_valid' and dataset != 'DeepJSONEval':
                        continue
                    pairs = joint[both_parsed] if metric in JOINTLY_PARSED else joint
                    delta = (pd.to_numeric(pairs[f'{metric}_b'], errors='coerce').astype(float)
                             - pd.to_numeric(pairs[f'{metric}_a'], errors='coerce').astype(float))
                    clusters = pairs.index.get_level_values('row_id')
                    out.append(dict(dataset=dataset, model=model, baseline=base, condition=other, metric=metric,
                                    paired_on='both_parsed' if metric in JOINTLY_PARSED else 'all_inputs',
                                    **bootstrap(delta.to_numpy(), clusters, n_boot)))
    return pd.DataFrame(out, columns=['dataset', 'model', 'baseline', 'condition', 'metric', 'paired_on',
                                      'n_pairs', 'difference', 'ci_low', 'ci_high'])


def replication(frame):
    """New unconstrained vLLM run versus the archived HF zero-shot run."""
    out = []
    for (dataset, model), part in frame.groupby(['dataset', 'model']):
        a = part[part.condition == 'archive_zero_shot'].set_index('row_id')
        b = part[part.condition == 'json_free'].set_index('row_id')
        joint = a.join(b, lsuffix='_archive', rsuffix='_new', how='inner')
        if joint.empty:
            continue
        same_text = (joint.raw_response_archive.fillna('').str.strip() == joint.raw_response_new.fillna('').str.strip())
        out.append(dict(dataset=dataset, model=model, n_pairs=len(joint),
                        identical_response=same_text.mean(),
                        parse_ok_archive=joint.parse_ok_archive.mean(), parse_ok_new=joint.parse_ok_new.mean(),
                        parse_ok_agreement=(joint.parse_ok_archive == joint.parse_ok_new).mean(),
                        exact_archive=pd.to_numeric(joint.exact_match_unconditional_archive).mean(),
                        exact_new=pd.to_numeric(joint.exact_match_unconditional_new).mean(),
                        exact_agreement=(joint.exact_match_unconditional_archive == joint.exact_match_unconditional_new).mean()))
    return pd.DataFrame(out)


def markdown(frame, digits=3):
    shown = frame.copy()
    for column in shown.columns:
        if pd.api.types.is_float_dtype(shown[column]):
            shown[column] = shown[column].map(lambda v: '' if pd.isna(v) else f'{v:.{digits}f}')
    header = '| ' + ' | '.join(map(str, shown.columns)) + ' |'
    rule = '| ' + ' | '.join('---' for _ in shown.columns) + ' |'
    body = ['| ' + ' | '.join(map(str, row)) + ' |' for row in shown.itertuples(index=False)]
    return '\n'.join([header, rule, *body])


def analyze(records, excluded=(), *, unwrap_root=False, n_boot=2000):
    retained = [r for r in records if r['model'] not in excluded]
    if not retained:
        raise ValueError('No model remains after exclusions')
    replication_records = [r for r in records if r['method'] in ('archive_zero_shot', 'json_free')]
    # Keep replication on the original responses even when testing unwrapping.
    if unwrap_root or excluded:
        comparison = replication(score_all(replication_records))
        frame = score_all(retained, unwrap_root=unwrap_root)
    else:
        frame = score_all(retained)
        comparison = replication(frame)
    return frame, by_condition(frame), contrasts(frame, n_boot), comparison


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--review-dir', type=Path, default=ROOT / 'pipeline' / 'outputs_review')
    parser.add_argument('--archive-dir', type=Path, default=ROOT / 'pipeline' / 'outputs')
    parser.add_argument('--out', type=Path, default=ROOT / 'reports' / 'review_response' / 'results')
    parser.add_argument('--bootstrap', type=int, default=2000)
    parser.add_argument('--exclude-models', nargs='+', default=[], metavar='MODEL_ID')
    parser.add_argument('--unwrap-root', action='store_true')
    parser.add_argument('--summary-name', type=Path, help='summary Markdown basename')
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    suffix = '_restricted' if args.exclude_models else ''
    if args.unwrap_root:
        suffix += '_unwrapped'
    summary_name = args.summary_name or Path(f'format_control_summary{suffix}.md')
    if summary_name.name != str(summary_name) or summary_name.suffix != '.md':
        parser.error('--summary-name must be a Markdown basename')
    if args.unwrap_root and not summary_name.stem.endswith('_unwrapped'):
        parser.error('an unwrapped summary name must end in _unwrapped.md')
    frame, summary, effects, rep = analyze(
        collect(args.review_dir, args.archive_dir), args.exclude_models,
        unwrap_root=args.unwrap_root, n_boot=args.bootstrap)
    frame.drop(columns=['raw_response']).to_csv(args.out / f'format_control_rows{suffix}.csv', index=False)
    summary.to_csv(args.out / f'format_control_by_condition{suffix}.csv', index=False)
    effects.to_csv(args.out / f'format_control_contrasts{suffix}.csv', index=False)
    rep.to_csv(args.out / f'format_control_replication{suffix}.csv', index=False)
    pooled = summary[summary.model == 'ALL'].drop(columns=['model'])
    (args.out / summary_name).write_text('\n\n'.join([
        '# Format-control results (generated; do not edit by hand)',
        f'Models pooled: {", ".join(sorted(frame.model.unique()))}. '
        f'Excluded from contrasts: {", ".join(args.exclude_models) or "none"}. '
        f'Root unwrapping: {"enabled" if args.unwrap_root else "disabled"}. '
        'Paired estimates and input-cluster bootstrap intervals both weight eligible model-input pairs equally.',
        '## Pooled over models, by condition', markdown(pooled),
        '## Paired contrasts pooled over models (condition minus baseline, 95% input-bootstrap CI)',
        markdown(effects[effects.model == 'ALL'].drop(columns=['model'])),
        '## Replication: new json_free run versus archived zero-shot run', markdown(rep),
    ]) + '\n', encoding='utf-8')
    print(f'Wrote {len(frame)} scored rows and 5 files to {args.out}')
    print(markdown(pooled[['dataset', 'condition', 'n_rows', 'parse_ok', 'exact_match_unconditional', 'omission_rate', 'unsupported_path_rate']]))


if __name__ == '__main__':
    main()
