# Format-control results (generated; do not edit by hand)

Models pooled: Qwen/Qwen3-8B, meta-llama/Llama-3.1-8B-Instruct, mistralai/Mistral-7B-Instruct-v0.3. Excluded from contrasts: google/gemma-3-4b-it. Root unwrapping: disabled. Paired estimates and input-cluster bootstrap intervals both weight eligible model-input pairs equally.

## Pooled over models, by condition

| dataset | condition | n_rows | raw_parse_ok | parse_ok | truncated | exact_match_unconditional | schema_valid | omission_rate | unsupported_path_rate | wrong_value_rate | exact_match | record_match_rate | record_decode_failures | root_wrapped | root_wrap_matches_title |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ARQA | archive_zero_shot | 1605 | 0.748 | 0.748 |  | 0.000 |  | 0.471 | 0.351 | 0.417 | 0.000 |  |  | 0.000 |  |
| ARQA | json_constrained | 1605 | 0.992 | 0.992 | 0.008 | 0.000 |  | 0.414 | 0.296 | 0.442 | 0.000 |  |  | 0.000 |  |
| ARQA | json_free | 1605 | 0.751 | 0.751 | 0.002 | 0.000 |  | 0.467 | 0.348 | 0.418 | 0.000 |  |  | 0.000 |  |
| ARQA | yaml | 1605 | 0.992 | 0.992 | 0.001 | 0.000 |  | 0.473 | 0.362 | 0.414 | 0.000 |  |  | 0.000 |  |
| DeepJSONEval | archive_zero_shot | 789 | 0.938 | 0.944 |  | 0.513 | 0.824 | 0.147 | 0.157 | 0.061 | 0.544 |  |  | 0.034 | 0.034 |
| DeepJSONEval | json_constrained | 789 | 0.995 | 0.995 | 0.005 | 0.617 | 0.973 | 0.014 | 0.003 | 0.076 | 0.620 |  |  | 0.000 | 0.000 |
| DeepJSONEval | json_free | 789 | 0.937 | 0.943 | 0.000 | 0.512 | 0.823 | 0.149 | 0.158 | 0.061 | 0.543 |  |  | 0.034 | 0.034 |
| DeepJSONEval | yaml | 789 | 0.627 | 0.928 | 0.001 | 0.365 | 0.619 | 0.315 | 0.328 | 0.054 | 0.393 |  |  | 0.232 | 0.225 |
| SchemaToJSON | archive_zero_shot | 1500 | 0.507 | 0.646 |  | 0.237 |  | 0.042 | 0.070 | 0.114 | 0.366 | 0.556 | 0.069 | 0.000 |  |
| SchemaToJSON | json_constrained | 1500 | 0.911 | 0.911 | 0.089 | 0.321 |  | 0.036 | 0.070 | 0.121 | 0.353 | 0.540 | 0.023 | 0.000 |  |
| SchemaToJSON | json_free | 1500 | 0.506 | 0.645 | 0.065 | 0.236 |  | 0.041 | 0.070 | 0.114 | 0.366 | 0.555 | 0.032 | 0.000 |  |
| SchemaToJSON | yaml | 1500 | 0.321 | 0.697 | 0.085 | 0.181 |  | 0.044 | 0.082 | 0.140 | 0.260 | 0.451 | 0.002 | 0.000 |  |

## Paired contrasts pooled over models (condition minus baseline, 95% input-bootstrap CI)

| dataset | baseline | condition | metric | paired_on | n_pairs | difference | ci_low | ci_high |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ARQA | json_free | json_constrained | parse_ok | all_inputs | 1605 | 0.240 | 0.227 | 0.253 |
| ARQA | json_free | json_constrained | exact_match_unconditional | all_inputs | 1605 | 0.000 | 0.000 | 0.000 |
| ARQA | json_free | json_constrained | root_wrapped | both_parsed | 1202 | 0.000 | 0.000 | 0.000 |
| ARQA | json_free | json_constrained | omission_rate | both_parsed | 1202 | 0.002 | -0.003 | 0.006 |
| ARQA | json_free | json_constrained | unsupported_path_rate | both_parsed | 1202 | -0.001 | -0.006 | 0.004 |
| ARQA | json_free | json_constrained | wrong_value_rate | both_parsed | 1202 | -0.001 | -0.004 | 0.002 |
| ARQA | json_free | json_constrained | exact_match | both_parsed | 1202 | 0.000 | 0.000 | 0.000 |
| ARQA | json_free | yaml | parse_ok | all_inputs | 1605 | 0.240 | 0.226 | 0.254 |
| ARQA | json_free | yaml | exact_match_unconditional | all_inputs | 1605 | 0.000 | 0.000 | 0.000 |
| ARQA | json_free | yaml | root_wrapped | both_parsed | 1193 | 0.000 | 0.000 | 0.000 |
| ARQA | json_free | yaml | omission_rate | both_parsed | 1193 | 0.021 | 0.007 | 0.035 |
| ARQA | json_free | yaml | unsupported_path_rate | both_parsed | 1193 | 0.017 | 0.001 | 0.035 |
| ARQA | json_free | yaml | wrong_value_rate | both_parsed | 1193 | -0.009 | -0.019 | 0.000 |
| ARQA | json_free | yaml | exact_match | both_parsed | 1193 | 0.000 | 0.000 | 0.000 |
| DeepJSONEval | json_free | json_constrained | parse_ok | all_inputs | 789 | 0.052 | 0.037 | 0.068 |
| DeepJSONEval | json_free | json_constrained | exact_match_unconditional | all_inputs | 789 | 0.105 | 0.075 | 0.136 |
| DeepJSONEval | json_free | json_constrained | schema_valid | both_parsed | 740 | 0.153 | 0.125 | 0.178 |
| DeepJSONEval | json_free | json_constrained | root_wrapped | both_parsed | 740 | -0.032 | -0.046 | -0.020 |
| DeepJSONEval | json_free | json_constrained | omission_rate | both_parsed | 740 | -0.138 | -0.160 | -0.116 |
| DeepJSONEval | json_free | json_constrained | unsupported_path_rate | both_parsed | 740 | -0.155 | -0.178 | -0.132 |
| DeepJSONEval | json_free | json_constrained | wrong_value_rate | both_parsed | 740 | 0.014 | 0.009 | 0.019 |
| DeepJSONEval | json_free | json_constrained | exact_match | both_parsed | 740 | 0.091 | 0.061 | 0.118 |
| DeepJSONEval | json_free | yaml | parse_ok | all_inputs | 789 | -0.015 | -0.037 | 0.006 |
| DeepJSONEval | json_free | yaml | exact_match_unconditional | all_inputs | 789 | -0.147 | -0.184 | -0.110 |
| DeepJSONEval | json_free | yaml | schema_valid | both_parsed | 688 | -0.192 | -0.230 | -0.154 |
| DeepJSONEval | json_free | yaml | root_wrapped | both_parsed | 688 | 0.190 | 0.154 | 0.227 |
| DeepJSONEval | json_free | yaml | omission_rate | both_parsed | 688 | 0.156 | 0.119 | 0.192 |
| DeepJSONEval | json_free | yaml | unsupported_path_rate | both_parsed | 688 | 0.159 | 0.119 | 0.199 |
| DeepJSONEval | json_free | yaml | wrong_value_rate | both_parsed | 688 | -0.007 | -0.013 | -0.001 |
| DeepJSONEval | json_free | yaml | exact_match | both_parsed | 688 | -0.134 | -0.172 | -0.096 |
| SchemaToJSON | json_free | json_constrained | parse_ok | all_inputs | 1500 | 0.265 | 0.252 | 0.279 |
| SchemaToJSON | json_free | json_constrained | exact_match_unconditional | all_inputs | 1500 | 0.085 | 0.071 | 0.101 |
| SchemaToJSON | json_free | json_constrained | root_wrapped | both_parsed | 960 | 0.000 | 0.000 | 0.000 |
| SchemaToJSON | json_free | json_constrained | omission_rate | both_parsed | 960 | -0.001 | -0.004 | 0.002 |
| SchemaToJSON | json_free | json_constrained | unsupported_path_rate | both_parsed | 960 | 0.001 | -0.002 | 0.004 |
| SchemaToJSON | json_free | json_constrained | wrong_value_rate | both_parsed | 960 | 0.002 | -0.001 | 0.005 |
| SchemaToJSON | json_free | json_constrained | exact_match | both_parsed | 960 | 0.000 | -0.009 | 0.009 |
| SchemaToJSON | json_free | yaml | parse_ok | all_inputs | 1500 | 0.051 | 0.033 | 0.070 |
| SchemaToJSON | json_free | yaml | exact_match_unconditional | all_inputs | 1500 | -0.055 | -0.077 | -0.033 |
| SchemaToJSON | json_free | yaml | root_wrapped | both_parsed | 694 | 0.000 | 0.000 | 0.000 |
| SchemaToJSON | json_free | yaml | omission_rate | both_parsed | 694 | 0.007 | 0.002 | 0.012 |
| SchemaToJSON | json_free | yaml | unsupported_path_rate | both_parsed | 694 | -0.000 | -0.009 | 0.008 |
| SchemaToJSON | json_free | yaml | wrong_value_rate | both_parsed | 694 | 0.037 | 0.028 | 0.046 |
| SchemaToJSON | json_free | yaml | exact_match | both_parsed | 694 | -0.135 | -0.171 | -0.097 |

## Replication: new json_free run versus archived zero-shot run

| dataset | model | n_pairs | identical_response | parse_ok_archive | parse_ok_new | parse_ok_agreement | exact_archive | exact_new | exact_agreement |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ARQA | Qwen/Qwen3-8B | 535 | 0.903 | 0.262 | 0.277 | 0.970 | 0.000 | 0.000 | 1.000 |
| ARQA | google/gemma-3-4b-it | 535 | 0.000 | 1.000 | 0.004 | 0.004 | 0.000 | 0.000 | 1.000 |
| ARQA | meta-llama/Llama-3.1-8B-Instruct | 535 | 0.944 | 1.000 | 1.000 | 1.000 | 0.000 | 0.000 | 1.000 |
| ARQA | mistralai/Mistral-7B-Instruct-v0.3 | 535 | 0.847 | 0.983 | 0.978 | 0.994 | 0.000 | 0.000 | 1.000 |
| DeepJSONEval | Qwen/Qwen3-8B | 263 | 1.000 | 1.000 | 1.000 | 1.000 | 0.650 | 0.650 | 1.000 |
| DeepJSONEval | google/gemma-3-4b-it | 263 | 0.000 | 0.996 | 0.004 | 0.008 | 0.521 | 0.000 | 0.479 |
| DeepJSONEval | meta-llama/Llama-3.1-8B-Instruct | 263 | 0.989 | 1.000 | 1.000 | 1.000 | 0.483 | 0.483 | 1.000 |
| DeepJSONEval | mistralai/Mistral-7B-Instruct-v0.3 | 263 | 0.981 | 0.833 | 0.829 | 0.996 | 0.407 | 0.403 | 0.996 |
| SchemaToJSON | Qwen/Qwen3-8B | 500 | 0.974 | 0.954 | 0.954 | 1.000 | 0.408 | 0.408 | 0.996 |
| SchemaToJSON | google/gemma-3-4b-it | 500 | 0.000 | 0.946 | 0.022 | 0.072 | 0.238 | 0.000 | 0.762 |
| SchemaToJSON | meta-llama/Llama-3.1-8B-Instruct | 500 | 0.742 | 0.066 | 0.068 | 0.994 | 0.016 | 0.014 | 0.998 |
| SchemaToJSON | mistralai/Mistral-7B-Instruct-v0.3 | 500 | 0.892 | 0.918 | 0.914 | 0.996 | 0.286 | 0.286 | 1.000 |
