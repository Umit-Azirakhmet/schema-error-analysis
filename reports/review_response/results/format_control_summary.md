# Format-control results (generated; do not edit by hand)

## Pooled over models, by condition

| dataset | condition | n_rows | raw_parse_ok | parse_ok | truncated | exact_match_unconditional | schema_valid | omission_rate | unsupported_path_rate | wrong_value_rate | exact_match | record_match_rate | record_decode_failures |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ARQA | archive_zero_shot | 2140 | 0.561 | 0.811 |  | 0.000 |  | 0.511 | 0.370 | 0.385 | 0.000 |  |  |
| ARQA | json_constrained | 2140 | 0.802 | 0.802 | 0.178 | 0.000 |  | 0.455 | 0.308 | 0.412 | 0.000 |  |  |
| ARQA | json_free | 2140 | 0.564 | 0.564 | 0.197 | 0.000 |  | 0.468 | 0.347 | 0.418 | 0.000 |  |  |
| ARQA | yaml | 2140 | 0.744 | 0.746 | 0.191 | 0.000 |  | 0.474 | 0.363 | 0.413 | 0.000 |  |  |
| DeepJSONEval | archive_zero_shot | 1052 | 0.703 | 0.957 |  | 0.515 | 0.838 | 0.114 | 0.121 | 0.071 | 0.538 |  |  |
| DeepJSONEval | json_constrained | 1052 | 0.746 | 0.746 | 0.253 | 0.463 | 0.973 | 0.014 | 0.003 | 0.076 | 0.620 |  |  |
| DeepJSONEval | json_free | 1052 | 0.702 | 0.708 | 0.175 | 0.384 | 0.821 | 0.150 | 0.158 | 0.061 | 0.542 |  |  |
| DeepJSONEval | yaml | 1052 | 0.471 | 0.699 | 0.217 | 0.274 | 0.616 | 0.317 | 0.330 | 0.054 | 0.392 |  |  |
| SchemaToJSON | archive_zero_shot | 2000 | 0.380 | 0.721 |  | 0.237 |  | 0.049 | 0.071 | 0.132 | 0.329 | 0.505 | 0.059 |
| SchemaToJSON | json_constrained | 2000 | 0.751 | 0.751 | 0.204 | 0.241 |  | 0.123 | 0.145 | 0.110 | 0.321 | 0.491 | 0.021 |
| SchemaToJSON | json_free | 2000 | 0.380 | 0.489 | 0.251 | 0.177 |  | 0.051 | 0.069 | 0.113 | 0.362 | 0.549 | 0.032 |
| SchemaToJSON | yaml | 2000 | 0.241 | 0.526 | 0.249 | 0.136 |  | 0.051 | 0.089 | 0.139 | 0.258 | 0.448 | 0.002 |

## Paired contrasts pooled over models (condition minus baseline, 95% input-bootstrap CI)

| dataset | baseline | condition | metric | paired_on | n_pairs | difference | ci_low | ci_high |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ARQA | json_free | json_constrained | parse_ok | all_inputs | 2140 | 0.238 | 0.225 | 0.251 |
| ARQA | json_free | json_constrained | exact_match_unconditional | all_inputs | 2140 | 0.000 | 0.000 | 0.000 |
| ARQA | json_free | json_constrained | omission_rate | both_parsed | 1202 | 0.002 | -0.003 | 0.006 |
| ARQA | json_free | json_constrained | unsupported_path_rate | both_parsed | 1202 | -0.001 | -0.006 | 0.004 |
| ARQA | json_free | json_constrained | wrong_value_rate | both_parsed | 1202 | -0.001 | -0.004 | 0.002 |
| ARQA | json_free | json_constrained | exact_match | both_parsed | 1202 | 0.000 | 0.000 | 0.000 |
| ARQA | json_free | yaml | parse_ok | all_inputs | 2140 | 0.181 | 0.170 | 0.192 |
| ARQA | json_free | yaml | exact_match_unconditional | all_inputs | 2140 | 0.000 | 0.000 | 0.000 |
| ARQA | json_free | yaml | omission_rate | both_parsed | 1193 | 0.021 | 0.002 | 0.031 |
| ARQA | json_free | yaml | unsupported_path_rate | both_parsed | 1193 | 0.017 | -0.005 | 0.028 |
| ARQA | json_free | yaml | wrong_value_rate | both_parsed | 1193 | -0.009 | -0.018 | 0.002 |
| ARQA | json_free | yaml | exact_match | both_parsed | 1193 | 0.000 | 0.000 | 0.000 |
| DeepJSONEval | json_free | json_constrained | parse_ok | all_inputs | 1052 | 0.038 | 0.026 | 0.050 |
| DeepJSONEval | json_free | json_constrained | exact_match_unconditional | all_inputs | 1052 | 0.079 | 0.056 | 0.102 |
| DeepJSONEval | json_free | json_constrained | schema_valid | both_parsed | 740 | 0.153 | 0.127 | 0.181 |
| DeepJSONEval | json_free | json_constrained | omission_rate | both_parsed | 740 | -0.138 | -0.164 | -0.120 |
| DeepJSONEval | json_free | json_constrained | unsupported_path_rate | both_parsed | 740 | -0.155 | -0.182 | -0.136 |
| DeepJSONEval | json_free | json_constrained | wrong_value_rate | both_parsed | 740 | 0.014 | 0.009 | 0.019 |
| DeepJSONEval | json_free | json_constrained | exact_match | both_parsed | 740 | 0.091 | 0.063 | 0.120 |
| DeepJSONEval | json_free | yaml | parse_ok | all_inputs | 1052 | -0.010 | -0.027 | 0.008 |
| DeepJSONEval | json_free | yaml | exact_match_unconditional | all_inputs | 1052 | -0.110 | -0.138 | -0.083 |
| DeepJSONEval | json_free | yaml | schema_valid | both_parsed | 688 | -0.192 | -0.236 | -0.151 |
| DeepJSONEval | json_free | yaml | omission_rate | both_parsed | 688 | 0.156 | 0.115 | 0.197 |
| DeepJSONEval | json_free | yaml | unsupported_path_rate | both_parsed | 688 | 0.159 | 0.123 | 0.209 |
| DeepJSONEval | json_free | yaml | wrong_value_rate | both_parsed | 688 | -0.007 | -0.015 | -0.002 |
| DeepJSONEval | json_free | yaml | exact_match | both_parsed | 688 | -0.134 | -0.167 | -0.088 |
| SchemaToJSON | json_free | json_constrained | parse_ok | all_inputs | 2000 | 0.262 | 0.248 | 0.276 |
| SchemaToJSON | json_free | json_constrained | exact_match_unconditional | all_inputs | 2000 | 0.064 | 0.053 | 0.075 |
| SchemaToJSON | json_free | json_constrained | omission_rate | both_parsed | 969 | -0.001 | -0.004 | 0.002 |
| SchemaToJSON | json_free | json_constrained | unsupported_path_rate | both_parsed | 969 | 0.009 | 0.003 | 0.017 |
| SchemaToJSON | json_free | json_constrained | wrong_value_rate | both_parsed | 969 | 0.002 | -0.002 | 0.005 |
| SchemaToJSON | json_free | json_constrained | exact_match | both_parsed | 969 | 0.000 | -0.009 | 0.008 |
| SchemaToJSON | json_free | yaml | parse_ok | all_inputs | 2000 | 0.037 | 0.022 | 0.052 |
| SchemaToJSON | json_free | yaml | exact_match_unconditional | all_inputs | 2000 | -0.041 | -0.058 | -0.024 |
| SchemaToJSON | json_free | yaml | omission_rate | both_parsed | 694 | 0.007 | 0.003 | 0.011 |
| SchemaToJSON | json_free | yaml | unsupported_path_rate | both_parsed | 694 | -0.000 | -0.013 | 0.004 |
| SchemaToJSON | json_free | yaml | wrong_value_rate | both_parsed | 694 | 0.037 | 0.029 | 0.048 |
| SchemaToJSON | json_free | yaml | exact_match | both_parsed | 694 | -0.135 | -0.189 | -0.111 |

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
