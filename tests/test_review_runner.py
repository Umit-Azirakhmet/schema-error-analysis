import importlib.util
import json
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'pipeline' / 'scripts' / 'run_review_experiments.py'


class Params:
    def __init__(self, **kwargs):
        self.__dict__.update(kwargs)


class FakeLLM:
    calls = []

    def __init__(self, **kwargs):
        self.kwargs = kwargs

    def generate(self, prompts, params, use_tqdm=False):
        FakeLLM.calls.append(len(prompts))
        if len(prompts) > 1:
            raise RuntimeError('batch failure')
        guided = getattr(params[0], 'guided_decoding', None)
        if guided is not None and getattr(guided, 'json', None) is not None and len(prompts[0]['prompt_token_ids']) % 2:
            raise ValueError('unsupported schema')
        text = '{"ok": true}' if guided is not None else 'ok: true'
        completion = types.SimpleNamespace(text=f' {text} ', finish_reason='stop', token_ids=[1, 2, 3])
        return [types.SimpleNamespace(outputs=[completion])]


class FakeTokenizer:
    def apply_chat_template(self, messages, **kwargs):
        return '<user>' + messages[0]['content']

    def __call__(self, text):
        return {'input_ids': list(range(len(text) // 50))}


class FakeDetokenizer:
    def _protected_step(self, next_token_id):
        return None


def fake_modules():
    vllm = types.ModuleType('vllm')
    vllm.__path__ = []
    vllm.__version__ = 'fake'
    vllm.LLM, vllm.SamplingParams = FakeLLM, Params
    sampling = types.ModuleType('vllm.sampling_params')
    sampling.GuidedDecodingParams = Params
    # load_engine applies a pod-side detokenizer hotfix and imports this
    # internal. The test never runs it; the class only has to import.
    v1 = types.ModuleType('vllm.v1')
    v1.__path__ = []
    engine = types.ModuleType('vllm.v1.engine')
    engine.__path__ = []
    detokenizer = types.ModuleType('vllm.v1.engine.detokenizer')
    detokenizer.FastIncrementalDetokenizer = FakeDetokenizer
    transformers = types.ModuleType('transformers')
    transformers.AutoTokenizer = types.SimpleNamespace(from_pretrained=lambda name: FakeTokenizer())
    return {
        'vllm': vllm,
        'vllm.sampling_params': sampling,
        'vllm.v1': v1,
        'vllm.v1.engine': engine,
        'vllm.v1.engine.detokenizer': detokenizer,
        'transformers': transformers,
    }


def load_runner():
    spec = importlib.util.spec_from_file_location('run_review_experiments', SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class RunnerTests(unittest.TestCase):
    def run_main(self, runner, out, *extra):
        argv = ['run', '--model', 'Qwen/Qwen3-8B', '--datasets', 'DeepJSONEval', '--max-rows', '4',
                '--output-dir', str(out), *extra]
        with mock.patch.object(sys, 'argv', argv), mock.patch.object(runner, 'model_revision', lambda m: 'sha'):
            runner.main()

    def test_generation_retry_fallback_resume_and_manifest(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(sys.modules, fake_modules()):
            runner = load_runner()
            self.run_main(runner, tmp, '--conditions', 'json_constrained', 'yaml', '--chunk-size', '4')
            folder = Path(tmp) / 'deepjsoneval_Qwen3-8B_json_constrained'
            rows = [json.loads(line) for line in (folder / 'responses.jsonl').read_text(encoding='utf-8').splitlines()]
            self.assertEqual([r['row_id'] for r in rows], [f'deepjson_{i}' for i in range(4)])
            self.assertTrue(all(r['error'] is None and r['raw_response'] == '{"ok": true}' for r in rows))
            self.assertEqual({r['constraint'] for r in rows} - {'row_json_schema', 'json_object'}, set())
            fallbacks = [r for r in rows if r['constraint'] == 'json_object']
            self.assertTrue(all('schema_constraint_error' in r for r in fallbacks))
            manifest = json.loads((folder / 'manifest.json').read_text(encoding='utf-8'))
            self.assertEqual((manifest['completed_rows'], manifest['failed_rows']), (4, 0))
            self.assertEqual(manifest['chat_template_kwargs']['enable_thinking'], False)
            yaml_rows = (Path(tmp) / 'deepjsoneval_Qwen3-8B_yaml' / 'responses.jsonl').read_text(encoding='utf-8').splitlines()
            self.assertEqual(json.loads(yaml_rows[0])['raw_response'], 'ok: true')

            FakeLLM.calls.clear()
            self.run_main(runner, tmp, '--conditions', 'json_constrained', 'yaml')
            self.assertEqual(FakeLLM.calls, [])
            self.assertEqual(len((folder / 'responses.jsonl').read_text(encoding='utf-8').splitlines()), 4)

    def test_json_free_prompt_matches_archived_zero_shot_prompt(self):
        with mock.patch.dict(sys.modules, fake_modules()):
            runner = load_runner()
        prompts = runner.Prompts()
        row = runner.load_rows('DeepJSONEval')[0]
        archived = next(json.loads(line) for path in sorted((ROOT / 'pipeline' / 'outputs').glob('*deepjsoneval*zero_shot/responses.jsonl'))
                        for line in path.read_text(encoding='utf-8').splitlines()[:1] if '"prompt": "' in line)
        self.assertEqual(prompts.build('DeepJSONEval', 'json_free', row), archived['prompt'])


if __name__ == '__main__':
    unittest.main()
