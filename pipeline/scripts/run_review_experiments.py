#!/usr/bin/env python3
"""Format-control generations for the reviewer response (vLLM, zero-shot).

Conditions, all on the archived inputs and decoding settings:
  json_free         archived zero-shot JSON prompt, unconstrained decoding
                    (doubles as a replication of the archived zero-shot runs)
  json_constrained  same prompt; DeepJSONEval decoding is constrained to the
                    row's supplied JSON Schema, ARQA and SchemaToJSON (which
                    have no formal schema) to syntactically valid JSON
  yaml              same task and fields, answer requested as one YAML document

Example:
  python pipeline/scripts/run_review_experiments.py --model Qwen/Qwen3-8B
  python pipeline/scripts/run_review_experiments.py --model Qwen/Qwen3-8B --max-rows 3
  python pipeline/scripts/run_review_experiments.py --model Qwen/Qwen3-8B --dry-run
"""
import argparse
import hashlib
import json
import os
import platform
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

PIPELINE = Path(__file__).resolve().parents[1]
ROOT = PIPELINE.parent
sys.path.insert(0, str(PIPELINE))

from src.datasets import load_arqa_dataset, load_deepjson_dataset, load_schema_to_json_dataset  # noqa: E402
from src.prompts import PromptManager  # noqa: E402

MODELS = [
    'google/gemma-3-4b-it',
    'meta-llama/Llama-3.1-8B-Instruct',
    'Qwen/Qwen3-8B',
    'mistralai/Mistral-7B-Instruct-v0.3',
]
DATASETS = ['ARQA', 'DeepJSONEval', 'SchemaToJSON']
CONDITIONS = ['json_free', 'json_constrained', 'yaml']
MAX_NEW_TOKENS = 4096


def load_rows(dataset):
    data = ROOT / 'data'
    if dataset == 'ARQA':
        return load_arqa_dataset(str(data / 'ARQA.csv'), str(data / 'ARQA_DB.csv'))
    if dataset == 'DeepJSONEval':
        return load_deepjson_dataset(str(data / 'DeepJSONEval.csv'))
    return load_schema_to_json_dataset(str(data / 'SchemaToJSON.csv'))


class Prompts:
    def __init__(self):
        self.json = PromptManager(str(PIPELINE / 'prompts' / 'prompting.md'))
        self.yaml = PromptManager(str(PIPELINE / 'prompts' / 'prompting_review.md'))
        for dataset in DATASETS:
            if not self.json.get_template(dataset, 'zero_shot') or not self.yaml.get_template(dataset, 'yaml'):
                raise SystemExit(f'Missing template for {dataset}')

    def build(self, dataset, condition, row):
        # Archived prompts were built from LF-only fields; a Windows checkout
        # turns CSV line endings into CRLF and silently changes the prompt.
        fields = {k: v.replace('\r\n', '\n') if isinstance(v, str) else v
                  for k, v in row['prompt_fields'].items()}
        fields['few_shots'] = ''
        if condition == 'yaml':
            return self.yaml.fill_prompt(self.yaml.get_template(dataset, 'yaml'), fields)
        return self.json.fill_prompt(self.json.get_template(dataset, 'zero_shot'), fields)


def slug(model):
    return model.split('/')[-1]


def run_dir(output_dir, dataset, model, condition):
    return Path(output_dir) / f'{dataset.lower()}_{slug(model)}_{condition}'


def completed_ids(path):
    done = set()
    if path.exists():
        with open(path, encoding='utf-8') as handle:
            for line in handle:
                if line.strip():
                    record = json.loads(line)
                    if record.get('error') is None:
                        done.add(record['row_id'])
    return done


def chat_template_kwargs(model):
    kwargs = {'tokenize': False, 'add_generation_prompt': True}
    if 'qwen3' in model.lower():
        kwargs['enable_thinking'] = False
    return kwargs


def model_dtype(model):
    return 'bfloat16' if 'gemma-3' in model.lower() else 'float16'


def install_gemma3_rope_hotfix():
    # Transformers >= 5 nests Gemma 3 RoPE by layer type and aliases that dict
    # as rope_scaling. vLLM 0.10.1.1 rejects any rope_scaling without a top-level
    # rope_type. Flatten it back to the single linear scaling this release
    # applies: global factor 8 at theta 1e6, sliding layers unscaled at 1e4.
    import vllm.transformers_utils.config as rope_config

    if getattr(rope_config.patch_rope_scaling, '_gemma3_hotfix', False):
        return

    def patch_rope_scaling(config):
        text_config = getattr(config, 'text_config', None)
        if text_config is not None:
            patch_rope_scaling(text_config)
        rope_scaling = getattr(config, 'rope_scaling', None)
        if isinstance(rope_scaling, dict) and 'rope_type' not in rope_scaling and 'type' not in rope_scaling:
            full = rope_scaling.get('full_attention')
            if isinstance(full, dict):
                sliding = rope_scaling.get('sliding_attention')
                sliding = sliding if isinstance(sliding, dict) else {}
                theta = float(full.get('rope_theta') or getattr(config, 'rope_theta', None) or 1_000_000.0)
                local = float(sliding.get('rope_theta') or getattr(config, 'rope_local_base_freq', None) or 10_000.0)
                flat = {
                    'rope_type': full.get('rope_type') or full.get('type') or 'linear',
                    'factor': full.get('factor', 8.0),
                    'rope_theta': theta,
                }
                for name, value in (('rope_theta', theta), ('rope_local_base_freq', local)):
                    try:
                        setattr(config, name, value)
                    except (AttributeError, TypeError, ValueError):
                        object.__setattr__(config, name, value)
                try:
                    config.rope_scaling = dict(flat)
                except (AttributeError, TypeError, ValueError):
                    rope_scaling.clear()
                    rope_scaling.update(flat)
                rope_scaling = getattr(config, 'rope_scaling', None)
                print(f'Gemma3 RoPE hotfix: {flat["rope_type"]} factor {flat["factor"]}, '
                      f'theta {theta:g}, sliding theta {local:g}')
            elif 'factor' in rope_scaling:
                rope_scaling['rope_type'] = 'linear'
            else:
                print('Gemma3 RoPE hotfix: unexpected rope_scaling keys:', sorted(rope_scaling))
        if rope_scaling is not None:
            rope_config.patch_rope_scaling_dict(rope_scaling)

    patch_rope_scaling._gemma3_hotfix = True
    rope_config.patch_rope_scaling = patch_rope_scaling


def install_detokenizer_prefix_hotfix():
    # vLLM 0.10.1.1 resets DecodeStream only when the error text is exactly
    # "Invalid prefix encountered". tokenizers 0.22 appends the token id and
    # both strings, so the reset never runs and generate() discards the
    # completion. The Gemma rerun applied this same edit on the pod, in
    # vllm/v1/engine/detokenizer.py (upstream vLLM PR 24159).
    from tokenizers.decoders import DecodeStream
    from vllm.v1.engine.detokenizer import FastIncrementalDetokenizer

    if getattr(FastIncrementalDetokenizer._protected_step, '_prefix_hotfix', False):
        return

    def _protected_step(self, next_token_id):
        try:
            return self.stream.step(self.tokenizer, next_token_id)
        except Exception as exc:
            if not str(exc).startswith('Invalid prefix encountered'):
                raise
            self.stream = DecodeStream(skip_special_tokens=self.skip_special_tokens)
            return self.stream.step(self.tokenizer, next_token_id)

    _protected_step._prefix_hotfix = True
    FastIncrementalDetokenizer._protected_step = _protected_step


def use_gemma_rope_hotfix(args):
    return 'gemma-3' in args.model.lower() and not args.no_gemma_hotfix


def load_engine(args):
    from transformers import AutoTokenizer
    from vllm import LLM

    install_detokenizer_prefix_hotfix()
    tokenizer = AutoTokenizer.from_pretrained(args.model)
    engine_kwargs = dict(
        model=args.model,
        dtype=model_dtype(args.model),
        max_model_len=args.max_model_len,
        gpu_memory_utilization=args.gpu_memory_utilization,
        seed=42,
    )
    if 'gemma-3' in args.model.lower():
        engine_kwargs['limit_mm_per_prompt'] = {'image': 0}
    if use_gemma_rope_hotfix(args):
        install_gemma3_rope_hotfix()
    return tokenizer, LLM(**engine_kwargs)


def guided_params(**kwargs):
    # Unbounded inter-token whitespace lets small models emit blank lines
    # until the token cap under a JSON grammar.
    kwargs['disable_any_whitespace'] = True
    try:
        from vllm.sampling_params import GuidedDecodingParams
        return 'guided_decoding', GuidedDecodingParams(**kwargs)
    except ImportError:
        from vllm.sampling_params import StructuredOutputsParams
        return 'structured_outputs', StructuredOutputsParams(**kwargs)


def sampling_params(dataset, condition, row, fallback=False):
    from vllm import SamplingParams

    base = dict(temperature=0.0, max_tokens=MAX_NEW_TOKENS)
    if condition != 'json_constrained':
        return SamplingParams(**base), 'none'
    if dataset == 'DeepJSONEval' and not fallback:
        name, params = guided_params(json=json.loads(row['prompt_fields']['schema']))
        return SamplingParams(**base, **{name: params}), 'row_json_schema'
    name, params = guided_params(json_object=True)
    return SamplingParams(**base, **{name: params}), 'json_object'


def token_ids(tokenizer, model, prompt):
    # Same two-step path as the archived HF runs (template text, then
    # tokenizer(text)), so any BOS the template and tokenizer both add is kept.
    text = tokenizer.apply_chat_template([{'role': 'user', 'content': prompt}],
                                         **chat_template_kwargs(model))
    return tokenizer(text)['input_ids']


def record(args, dataset, condition, row, prompt, ids, constraint, output=None, error=None, latency_ms=None):
    completion = output.outputs[0] if output is not None else None
    return {
        'run_id': f'review_{dataset.lower()}_{slug(args.model)}_{condition}',
        'dataset': dataset,
        'model': args.model,
        'method': condition,
        'row_id': row['row_id'],
        'row_index': int(row['row_index']),
        'prompt': prompt,
        'prompt_sha256': hashlib.sha256(prompt.encode('utf-8')).hexdigest(),
        'raw_response': completion.text.strip() if completion else None,
        'finish_reason': completion.finish_reason if completion else None,
        'constraint': constraint,
        'gold_json_raw': row['gold_json_raw'],
        'input_tokens': len(ids) if ids is not None else None,
        'output_tokens': len(completion.token_ids) if completion else None,
        'latency_ms': latency_ms,
        'error': error,
        'timestamp': datetime.now(timezone.utc).isoformat(),
    }


def generate_rows(args, tokenizer, engine, dataset, condition, rows, prompts):
    """Generate one chunk; on an engine error, retry each row on its own."""
    built = []
    for row in rows:
        prompt = prompts.build(dataset, condition, row)
        built.append((row, prompt, token_ids(tokenizer, args.model, prompt)))

    def run(batch, fallback=False):
        params = [sampling_params(dataset, condition, row, fallback) for row, _, _ in batch]
        start = time.time()
        outputs = engine.generate([{'prompt_token_ids': ids} for _, _, ids in batch],
                                  [p for p, _ in params], use_tqdm=False)
        latency = (time.time() - start) * 1000 / len(batch)
        return [record(args, dataset, condition, row, prompt, ids, constraint, output, latency_ms=latency)
                for (row, prompt, ids), (_, constraint), output in zip(batch, params, outputs)]

    try:
        return run(built)
    except Exception as exc:
        print(f'  chunk failed ({type(exc).__name__}: {exc}); retrying rows one by one', flush=True)
    results = []
    for item in built:
        try:
            results.extend(run([item]))
            continue
        except Exception as exc:
            error = f'{type(exc).__name__}: {exc}'
        if condition == 'json_constrained' and dataset == 'DeepJSONEval':
            try:
                fallback = run([item], fallback=True)
                fallback[0]['schema_constraint_error'] = error
                results.extend(fallback)
                continue
            except Exception as exc:
                error = f'{type(exc).__name__}: {exc}'
        row, prompt, ids = item
        results.append(record(args, dataset, condition, row, prompt, ids, 'none', error=error))
    return results


def versions():
    found = {'python': platform.python_version()}
    for package in ('vllm', 'transformers', 'torch', 'xgrammar'):
        try:
            found[package] = __import__(package).__version__
        except Exception:
            found[package] = None
    try:
        import torch
        found['gpu'] = torch.cuda.get_device_name(0) if torch.cuda.is_available() else None
    except Exception:
        found['gpu'] = None
    return found


def model_revision(model):
    try:
        from huggingface_hub import HfApi
        return HfApi().model_info(model).sha
    except Exception:
        return None


def write_manifest(path, args, dataset, condition, total):
    responses = path / 'responses.jsonl'
    latest = {}
    if responses.exists():
        with open(responses, encoding='utf-8') as handle:
            for line in handle:
                if line.strip():
                    item = json.loads(line)
                    latest[item['row_id']] = item
    manifest = {
        'run_id': f'review_{dataset.lower()}_{slug(args.model)}_{condition}',
        'updated_at': datetime.now(timezone.utc).isoformat(),
        'dataset': dataset,
        'model': args.model,
        'model_revision': model_revision(args.model),
        'condition': condition,
        'method': 'zero_shot',
        'engine': 'vllm',
        'gemma_rope_hotfix': use_gemma_rope_hotfix(args),
        'dtype': model_dtype(args.model),
        'max_model_len': args.max_model_len,
        'generation_config': {'temperature': 0, 'max_new_tokens': MAX_NEW_TOKENS},
        'guided_decoding': ({'DeepJSONEval': 'row JSON Schema', 'ARQA': 'json_object',
                             'SchemaToJSON': 'json_object'}[dataset] + ', disable_any_whitespace=True'
                            if condition == 'json_constrained' else None),
        'chat_template_kwargs': chat_template_kwargs(args.model),
        'versions': versions(),
        'total_rows': total,
        'completed_rows': sum(r.get('error') is None for r in latest.values()),
        'failed_rows': sum(r.get('error') is not None for r in latest.values()),
        'finish_reasons': {k: sum(r.get('finish_reason') == k for r in latest.values())
                           for k in sorted({str(r.get('finish_reason')) for r in latest.values()})},
    }
    (path / 'manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--model', required=True, choices=MODELS)
    parser.add_argument('--datasets', nargs='+', default=DATASETS, choices=DATASETS)
    parser.add_argument('--conditions', nargs='+', default=CONDITIONS, choices=CONDITIONS)
    parser.add_argument('--max-rows', type=int, default=None, help='smoke test: first N rows per dataset')
    parser.add_argument('--no-gemma-hotfix', action='store_true', help='skip the Gemma RoPE compatibility patch')
    parser.add_argument('--chunk-size', type=int, default=64)
    parser.add_argument('--max-model-len', type=int, default=24576)
    parser.add_argument('--gpu-memory-utilization', type=float, default=0.90)
    parser.add_argument('--output-dir', default=str(PIPELINE / 'outputs_review'))
    parser.add_argument('--dry-run', action='store_true', help='build prompts only; no GPU needed')
    args = parser.parse_args()
    if args.max_rows is not None and args.output_dir == str(PIPELINE / 'outputs_review'):
        args.output_dir = str(PIPELINE / 'outputs_review_smoke')

    prompts = Prompts()
    data = {dataset: load_rows(dataset)[:args.max_rows] for dataset in args.datasets}
    if args.dry_run:
        for dataset, rows in data.items():
            for condition in args.conditions:
                prompt = prompts.build(dataset, condition, rows[0])
                print(f'{dataset:13s} {condition:17s} rows={len(rows):4d} first_prompt_chars={len(prompt)}')
        print('Dry run OK: prompts build for every dataset and condition.')
        return

    tokenizer, engine = load_engine(args)
    for dataset, rows in data.items():
        for condition in args.conditions:
            path = run_dir(args.output_dir, dataset, args.model, condition)
            path.mkdir(parents=True, exist_ok=True)
            responses = path / 'responses.jsonl'
            done = completed_ids(responses)
            todo = [row for row in rows if row['row_id'] not in done]
            print(f'[{dataset} | {condition}] {len(done)} done, {len(todo)} to go -> {path}', flush=True)
            for start in range(0, len(todo), args.chunk_size):
                chunk = todo[start:start + args.chunk_size]
                results = generate_rows(args, tokenizer, engine, dataset, condition, chunk, prompts)
                with open(responses, 'a', encoding='utf-8') as handle:
                    for item in results:
                        handle.write(json.dumps(item, ensure_ascii=False) + '\n')
                    handle.flush()
                    os.fsync(handle.fileno())
                print(f'  {min(start + args.chunk_size, len(todo))}/{len(todo)} rows written', flush=True)
            manifest = write_manifest(path, args, dataset, condition, len(rows))
            print(f'  finished: completed={manifest["completed_rows"]} failed={manifest["failed_rows"]} '
                  f'finish_reasons={manifest["finish_reasons"]}', flush=True)
    print('ALL DONE')


if __name__ == '__main__':
    main()
