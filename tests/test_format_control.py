import json
import tempfile
import unittest
from pathlib import Path

from analysis.format_control import (analyze, by_condition, contrasts, parse_response, replication, score,
                                     score_all)
from analysis.prose_vs_json import in_prose, value_rows
from analysis.few_shot_mechanisms import demonstration_indices

GOLD = json.dumps({'name': 'Ada Lovelace', 'year': 1815, 'tags': ['math', 'poetry']})
SCHEMA = {'type': 'object', 'required': ['name', 'year'],
          'properties': {'name': {'type': 'string'}, 'year': {'type': 'integer'},
                         'tags': {'type': 'array', 'items': {'type': 'string'}}}}


class ParseTests(unittest.TestCase):
    def test_json_with_prose_envelope_is_extracted_but_not_raw_valid(self):
        self.assertEqual(parse_response('Here you go: {"a": 1} thanks', 'json_free')[:2], (False, True))

    def test_yaml_fenced_with_separator_is_extracted(self):
        raw_ok, ok, value = parse_response('```yaml\n---\nname: "x"\nyear: 3\n```', 'yaml')
        self.assertEqual((raw_ok, ok, value), (False, True, {'name': 'x', 'year': 3}))

    def test_yaml_scalar_document_is_not_a_mapping(self):
        self.assertEqual(parse_response('just prose', 'yaml')[:2], (False, False))

    def test_truncated_json_fails(self):
        self.assertFalse(parse_response('{"a": [1, 2', 'json_free')[1])


class ScoreTests(unittest.TestCase):
    def test_root_wrap_sensitivity(self):
        text = 'example:\n  name: Ada Lovelace\n  year: 1815\n  tags: [math, poetry]'
        schema = {**SCHEMA, 'title': 'example'}
        original = score('DeepJSONEval', 'yaml', text, GOLD, schema)
        unwrapped = score('DeepJSONEval', 'yaml', text, GOLD, schema, unwrap_root=True)
        self.assertEqual((original['root_wrapped'], original['root_wrap_matches_title']), (1, 1))
        self.assertEqual(original['omission_rate'], 1)
        self.assertEqual((unwrapped['root_wrapped'], unwrapped['exact_match']), (1, 1))

    def test_fixed_seed_demonstrations_exclude_current_input(self):
        self.assertEqual(demonstration_indices(263, 100), (57, 12, 141))
        self.assertEqual(demonstration_indices(263, 57), (58, 12, 141))

    def test_equivalent_json_and_yaml_score_identically(self):
        as_json = score('DeepJSONEval', 'json_free', GOLD, GOLD, SCHEMA)
        as_yaml = score('DeepJSONEval', 'yaml', 'name: "Ada Lovelace"\nyear: 1815\ntags:\n  - "math"\n  - "poetry"\n', GOLD, SCHEMA)
        for key in ('exact_match', 'omission_rate', 'unsupported_path_rate', 'wrong_value_rate', 'schema_valid'):
            self.assertEqual(as_json[key], as_yaml[key], key)
        self.assertEqual(as_yaml['exact_match'], 1.0)

    def test_omission_hallucination_and_wrong_value(self):
        row = score('DeepJSONEval', 'json_free', json.dumps({'name': 'Ada', 'tags': ['math', 'poetry'], 'extra': 1}), GOLD, SCHEMA)
        self.assertAlmostEqual(row['omission_rate'], 1 / 4)
        self.assertAlmostEqual(row['wrong_value_rate'], 1 / 4)
        self.assertAlmostEqual(row['unsupported_path_rate'], 1 / 4)
        self.assertEqual(row['schema_valid'], 0.0)

    def test_integer_past_float_range_stays_exact(self):
        huge = 10 ** 1000
        gold = json.dumps({'n': huge})
        self.assertEqual(score('ARQA', 'json_free', gold, gold)['exact_match'], 1.0)
        changed = score('ARQA', 'json_free', json.dumps({'n': huge + 1}), gold)
        self.assertEqual((changed['exact_match'], changed['wrong_value_rate']), (0.0, 1.0))
        self.assertEqual(score('ARQA', 'json_free', json.dumps({'n': 20}), json.dumps({'n': 20.0}))['exact_match'], 1.0)

    def test_yaml_date_is_compared_as_its_iso_string(self):
        gold = json.dumps({'d': '2024-01-02'})
        self.assertEqual(score('DeepJSONEval', 'yaml', 'd: 2024-01-02', gold)['exact_match'], 1.0)

    def test_unparsed_response_counts_as_unconditional_failure(self):
        row = score('ARQA', 'json_free', 'no answer', GOLD)
        self.assertEqual(row['exact_match_unconditional'], 0.0)
        self.assertTrue(row['omission_rate'] != row['omission_rate'])

    def test_schematojson_string_and_mapping_records_are_equivalent(self):
        gold = json.dumps({'cell_index': [[1, 2, 0]], 'cell_record': [json.dumps({'value': '8', 'type': 'Other'})]})
        as_yaml = 'cell_index:\n  - [1, 2, 0]\ncell_record:\n  - value: "8"\n    type: "Other"\n'
        self.assertEqual(score('SchemaToJSON', 'yaml', as_yaml, gold)['exact_match'], 1.0)
        self.assertEqual(score('SchemaToJSON', 'json_free', gold, gold)['exact_match'], 1.0)
        broken = json.dumps({'cell_index': [[1, 2, 0]], 'cell_record': ['{"value": "8", "type": Other}']})
        row = score('SchemaToJSON', 'json_free', broken, gold)
        self.assertEqual((row['record_decode_failures'], row['exact_match']), (1, 0.0))


class PipelineTests(unittest.TestCase):
    def test_exclusion_applies_to_contrasts_and_preserves_replication(self):
        records = [
            dict(dataset='ARQA', model=model, method=method, row_id='a',
                 raw_response=GOLD, gold_json_raw=GOLD)
            for model in ('keep', 'exclude')
            for method in ('archive_zero_shot', 'json_free', 'json_constrained')
        ]
        rows, _, effects, rep = analyze(records, ['exclude'], n_boot=5)
        self.assertEqual(set(rows.model), {'keep'})
        self.assertEqual(set(effects.model), {'keep', 'ALL'})
        self.assertEqual(set(rep.model), {'keep', 'exclude'})

    def test_end_to_end_tables(self):
        with tempfile.TemporaryDirectory() as tmp:
            review, archive = Path(tmp) / 'review', Path(tmp) / 'archive'
            responses = {'json_free': [GOLD, 'oops'], 'json_constrained': [GOLD, GOLD],
                         'yaml': ['name: "Ada Lovelace"\nyear: 1815\n', 'name: "Ada Lovelace"\nyear: 1815\ntags: ["math", "poetry"]\n']}
            for condition, raws in responses.items():
                folder = review / f'arqa_m_{condition}'
                folder.mkdir(parents=True)
                with open(folder / 'responses.jsonl', 'w', encoding='utf-8') as handle:
                    for i, raw in enumerate(raws):
                        handle.write(json.dumps(dict(dataset='ARQA', model='org/m', method=condition, row_id=str(i),
                                                     raw_response=raw, gold_json_raw=GOLD, error=None,
                                                     finish_reason='stop')) + '\n')
            folder = archive / 'run_zero'
            folder.mkdir(parents=True)
            (folder / 'manifest.json').write_text(json.dumps(dict(dataset='ARQA', model='org/m', method='zero_shot')))
            with open(folder / 'responses.jsonl', 'w', encoding='utf-8') as handle:
                for i, raw in enumerate([GOLD, 'oops']):
                    handle.write(json.dumps(dict(row_id=str(i), raw_response=raw, gold_json_raw=GOLD, error=None)) + '\n')
            from analysis.format_control import collect
            frame = score_all(collect(review, archive))
            summary = by_condition(frame)
            pooled = summary[(summary.model == 'ALL')].set_index('condition')
            self.assertEqual(pooled.loc['json_free', 'parse_ok'], 0.5)
            self.assertEqual(pooled.loc['json_constrained', 'exact_match_unconditional'], 1.0)
            effects = contrasts(frame, n_boot=50).set_index(['model', 'condition', 'metric'])
            self.assertAlmostEqual(effects.loc[('ALL', 'json_constrained', 'parse_ok'), 'difference'], 0.5)
            yaml_omission = effects.loc[('ALL', 'yaml', 'omission_rate')]
            self.assertEqual((yaml_omission.n_pairs, yaml_omission.difference), (1, 0.5))
            rep = replication(frame).iloc[0]
            self.assertEqual((rep.identical_response, rep.exact_agreement), (1.0, 1.0))


class ProseTests(unittest.TestCase):
    def test_number_and_string_matching(self):
        self.assertTrue(in_prose(1815, 'born in 1815.'))
        self.assertFalse(in_prose(18, 'born in 1815'))
        self.assertTrue(in_prose(20.0, 'a dose of 20 mg'))
        self.assertTrue(in_prose('Ada Lovelace', 'Name: ada  lovelace'))
        self.assertIsNone(in_prose(True, 'true'))
        self.assertIsNone(in_prose('ab', 'ab'))

    def test_value_states(self):
        raw = ('PART 1 - Natural Language Response: Ada Lovelace was born in 1815 and liked poetry.\n'
               'PART 2 - JSON Response: {"person": {"name": "Ada Lovelace"}, "year": 1816}')
        _, rows = value_rows(dict(model='m', row_id='1', raw_response=raw, gold_json_raw=GOLD))
        states = {json.loads(r['path'])[0] if len(json.loads(r['path'])) == 1 else tuple(json.loads(r['path'])): (r['prose'], r['json']) for r in rows}
        self.assertEqual(states['name'], ('stated', 'misplaced'))
        self.assertEqual(states['year'], ('stated', 'wrong'))
        self.assertEqual(states[('tags', 1)], ('stated', 'missing'))
        self.assertEqual(states[('tags', 0)], ('absent', 'missing'))


if __name__ == '__main__':
    unittest.main()
