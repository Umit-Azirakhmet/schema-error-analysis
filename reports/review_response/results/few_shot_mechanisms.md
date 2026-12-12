# DeepJSONEval few-shot diagnostics

A copy is a whitespace-stripped text match to the first 200 characters of an assigned gold demonstration. Zero-shot overlap uses the demonstrations that would have been assigned. A delimiter repair tests parseability only.

| model | method | responses | syntax_failures | fixed_by_one_closer | copies_demonstration | copies_and_schema_invalid | schema_invalid | demonstration_sets | most_common_triple_inputs | most_common_triple_share |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen/Qwen3-8B | few_shot | 263 | 188 | 188 | 0 | 0 | 13 | 4 | 122 | 0.464 |
| Qwen/Qwen3-8B | zero_shot | 263 | 0 | 0 | 0 | 0 | 5 | 4 | 122 | 0.464 |
| google/gemma-3-4b-it | few_shot | 263 | 0 | 0 | 195 | 195 | 263 | 4 | 122 | 0.464 |
| google/gemma-3-4b-it | zero_shot | 263 | 1 | 0 | 0 | 0 | 32 | 4 | 122 | 0.464 |
| meta-llama/Llama-3.1-8B-Instruct | few_shot | 263 | 148 | 88 | 30 | 18 | 35 | 4 | 122 | 0.464 |
| meta-llama/Llama-3.1-8B-Instruct | zero_shot | 263 | 0 | 0 | 0 | 0 | 58 | 4 | 122 | 0.464 |
| mistralai/Mistral-7B-Instruct-v0.3 | few_shot | 263 | 61 | 10 | 3 | 2 | 103 | 4 | 122 | 0.464 |
| mistralai/Mistral-7B-Instruct-v0.3 | zero_shot | 263 | 44 | 3 | 0 | 0 | 68 | 4 | 122 | 0.464 |
