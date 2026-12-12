"""Measure delimiter sensitivity and demonstration overlap on DeepJSONEval."""

import argparse
import json
import random
from collections import Counter
from pathlib import Path

import pandas as pd

from analysis.format_control import ROOT, deepjson_schemas, latest_records, markdown, parse_response
from scripts.Error_detector import extract_json_candidate
from scripts.opportunity_metrics import schema_errors


def demonstration_indices(size, current, seed=42, shots=3):
    candidates = [index for index in range(size) if index != current]
    return tuple(random.Random(seed).sample(candidates, min(shots, len(candidates))))


def compact(text):
    return ''.join(text.split())


def measure(records, demonstrations, schemas):
    counts = Counter()
    for row in records:
        row_id = row['row_id']
        text = row.get('raw_response') or ''
        _, parsed, value = parse_response(text, 'json_free')
        if not parsed:
            counts['syntax_failures'] += 1
            candidate = extract_json_candidate(text)[0] or text
            if any(parse_response(candidate.rstrip() + closer, 'json_free')[1] for closer in ('}', ']')):
                counts['fixed_by_one_closer'] += 1
        normalized = compact(text)
        if any(prefix and prefix in normalized for prefix in demonstrations[row_id]):
            counts['copies_demonstration'] += 1
            if parsed:
                errors, _ = schema_errors(value, schemas[row_id])
                if errors:
                    counts['copies_and_schema_invalid'] += 1
        if parsed:
            counts['schema_invalid'] += bool(schema_errors(value, schemas[row_id])[0])
    return dict(responses=len(records), **{name: counts[name] for name in (
        'syntax_failures', 'fixed_by_one_closer', 'copies_demonstration',
        'copies_and_schema_invalid', 'schema_invalid')})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive-dir', type=Path, default=ROOT / 'pipeline' / 'outputs')
    parser.add_argument('--out', type=Path, default=ROOT / 'reports' / 'review_response' / 'results')
    args = parser.parse_args()
    schemas = deepjson_schemas()
    from src.datasets import load_deepjson_dataset

    dataset = load_deepjson_dataset(str(ROOT / 'data' / 'DeepJSONEval.csv'))
    rows = []
    for manifest_path in sorted(args.archive_dir.glob('*/manifest.json')):
        meta = json.loads(manifest_path.read_text(encoding='utf-8'))
        if meta['dataset'] != 'DeepJSONEval' or meta['method'] not in ('zero_shot', 'few_shot'):
            continue
        triples = [demonstration_indices(len(dataset), index) for index in range(len(dataset))]
        prefixes = {
            row['row_id']: [compact(dataset[j]['gold_json_raw'])[:200] for j in triple]
            for row, triple in zip(dataset, triples)
        }
        counts = Counter(triples)
        records = latest_records(manifest_path.with_name('responses.jsonl'))
        if {row['row_id'] for row in records} != prefixes.keys():
            raise ValueError(f'Run does not cover the full dataset: {manifest_path}')
        common = counts.most_common(1)[0][1]
        rows.append(dict(model=meta['model'], method=meta['method'], **measure(records, prefixes, schemas),
                         demonstration_sets=len(counts), most_common_triple_inputs=common,
                         most_common_triple_share=common / len(dataset)))
    result = pd.DataFrame(rows).sort_values(['model', 'method'])
    args.out.mkdir(parents=True, exist_ok=True)
    result.to_csv(args.out / 'few_shot_mechanisms.csv', index=False)
    (args.out / 'few_shot_mechanisms.md').write_text(
        '# DeepJSONEval few-shot diagnostics\n\n'
        'A copy is a whitespace-stripped text match to the first 200 characters of an assigned gold demonstration. '
        'Zero-shot overlap uses the demonstrations that would have been assigned. '
        'A delimiter repair tests parseability only.\n\n' + markdown(result) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
