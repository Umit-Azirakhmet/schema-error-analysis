# Gemma vLLM diagnostic status

The original vLLM rerun failed to reproduce Gemma 3 4B's Hugging Face generations. Responses often degenerated and reached the output cap. The current paper reports that failure and pools Qwen, Llama, and Mistral for format control. Gemma's original responses remain in the prompting and prose analyses.

The isolated diagnostic ran the first ten free-JSON inputs per dataset on an NVIDIA A100 80GB PCIe using vLLM 0.10.1.1, Transformers 4.55.4, PyTorch 2.7.1+cu126, and checkpoint `093f9f388b31de276ce2de164bdc2081324b9767`. The Gemma RoPE patch was disabled. The detokenizer reset remained in place. The pinned checkpoint loaded successfully.

| Dataset | Matched rows | Original parses | Diagnostic raw parses | Diagnostic intended-answer parses | Output-cap hits | Normal stops | Identical response text |
|---|---:|---:|---:|---:|---:|---:|---:|
| ARQA | 10 | 10 | 0 | 0 | 6 | 4 | 0 |
| DeepJSONEval | 10 | 10 | 0 | 1 | 9 | 1 | 0 |
| SchemaToJSON | 10 | 10 | 0 | 0 | 9 | 1 | 0 |
| Total | 30 | 30 | 0 | 1 | 24 | 6 | 0 |

**Decision.** The diagnostic did not reproduce the original generations. The pinned version combination and removal of the RoPE patch were insufficient to recover parsing. The cause remains unresolved because the diagnostic changes multiple settings and does not isolate an engine, model, or tokenizer effect. The full rerun was skipped and Gemma remains excluded from the format-control comparison.

The thirty responses and three manifests were downloaded and verified against archive SHA-256 `4b0e4c62f3973ecb6285468fbde4412136ecd199d2aaf9e53752437ea85cfa0e`. Runpod confirmed that pod `kzl0s8njt7hcae` stopped after collection.
