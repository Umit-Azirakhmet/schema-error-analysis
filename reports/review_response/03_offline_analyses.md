# 03: Offline analyses (your PC, no GPU)

Goal: the tables that answer "is this about JSON specifically?". There are two analyses:

| Analysis | Input | Needs the GPU run? | Output |
| --- | --- | --- | --- |
| A. Prose versus JSON | Archived NL→format DeepJSONEval runs (already in the repository) | No. Already run; rerun to confirm. | `results/prose_vs_json_*` |
| B. Format control | The new runs from document 02, plus the archived zero-shot runs | Yes | `results/format_control_*` |

All commands are PowerShell, run inside the repository folder `schema-error-analysis`.

## Step 1: set up the terminal (every new PowerShell window)

```powershell
$env:PYTHONPATH = "$PWD;$PWD/.revision-deps"
python -c "import pandas, numpy, yaml, jsonschema; print('ready')"
```

You should see `ready`.

> If you see `No module named ...`: run `pip install pandas numpy pyyaml jsonschema referencing` and repeat the check.

## Step 2: run the tests (1 minute)

```powershell
python -m unittest tests.test_format_control tests.test_review_runner
```

You should see `OK` at the end (some loading messages above it are normal).

## Analysis A: prose versus JSON (works now)

### What it measures

In NL→format, each model first writes the answer in prose (PART 1), then converts it to JSON (PART 2). For every DeepJSONEval gold value that can be matched literally (numbers, and strings of at least three characters), we check whether the prose states it, and what happened to it in the JSON:

| JSON state | Meaning |
| --- | --- |
| correct | The value is at the gold path |
| wrong | The gold path holds a different value |
| misplaced | The value appears in the JSON, but only at a different path (structural error) |
| missing | The value is absent from the JSON |

A value the prose states but the JSON gets wrong, misplaces, or drops was lost **while writing the JSON**: the model demonstrably had it. This is direct evidence of loss that is tied to producing structured output. Because prose matching is literal, paraphrased values count as "not stated", so this loss estimate is a lower bound.

### Run it

```powershell
python -m analysis.prose_vs_json
```

You should see a table with one row per model and an `ALL` row, then `Wrote 3 files to ...\reports\review_response\results`.

### Results already obtained (archived data, 949 of 1,052 responses eligible, 10,359 gold values)

These are real results from the archive, not placeholders. They are in `results/prose_vs_json_by_model.csv`.

| Model | Values stated in prose but lost in JSON | Share of that loss that is misplacement |
| --- | --- | --- |
| Qwen3-8B | 9.7% | 58.8% |
| Gemma-3-4B | 10.2% | 12.2% |
| Llama-3.1-8B | 16.8% | 28.3% |
| Mistral-7B | 34.3% | 69.1% |
| All | 16.6% | 48.7% |

Reading: one in six gold values that a model correctly stated in prose did not survive into the JSON at the right place, and about half of those were present but put at the wrong path. Spot checks of these cases found wrong nesting (a whole sub-object placed under the wrong parent) and schema echoing (the model returns the schema itself instead of an instance). These are failures of producing the structure, not of understanding the text.

Caveats to state in the paper: DeepJSONEval only; literal matching; "misplaced" can occasionally match a common value (for example the number 1) that appears elsewhere.

## Analysis B: format control (after document 02)

### Run it

Check that the new runs are present, then analyze (takes 2 to 5 minutes):

```powershell
python pipeline/scripts/check_review_outputs.py
python -m analysis.format_control
```

You should see `36 of 36 runs complete.`, then `Wrote ... scored rows and 5 files to ...\reports\review_response\results`, then a small table.

### Output files (in `reports/review_response/results/`)

| File | Content |
| --- | --- |
| `format_control_summary.md` | The three tables below, ready to read |
| `format_control_by_condition.csv` | Every metric by dataset, model (and `ALL`), condition |
| `format_control_contrasts.csv` | Paired differences with 95% bootstrap intervals |
| `format_control_replication.csv` | New `json_free` versus archived zero-shot |
| `format_control_rows.csv` | One scored row per generation (for checks) |

### The metrics (one scorer for all formats)

| Metric | Kind | Definition |
| --- | --- | --- |
| `raw_parse_ok` | format | The whole response parses as one mapping (JSON object or YAML mapping) |
| `parse_ok` | format | Parses after removing code fences and surrounding prose |
| `truncated` | format | Hit the 4,096-token cap |
| `schema_valid` | format and content | DeepJSONEval only: parsed answer passes its JSON Schema |
| `omission_rate` | content | Share of gold scalar paths absent from the answer |
| `unsupported_path_rate` | content | Share of answer paths that are not in the gold (a gold-relative hallucination proxy) |
| `wrong_value_rate` | content | Share of gold paths present with a different value |
| `exact_match` | content | Answer equals gold (SchemaToJSON: same multiset of coordinate-aligned records) |
| `exact_match_unconditional` | both | `exact_match`, with unparseable answers counted as failures |
| `record_decode_failures` | format | SchemaToJSON JSON only: serialized records that do not decode |

Scalars are compared format-neutrally: numbers numerically (so `20` equals `20.0`), strings with surrounding spaces trimmed, YAML dates as ISO strings. SchemaToJSON records are compared as decoded objects, so JSON's escaped strings and YAML's mappings are equivalent. Content metrics use only answers that parse; contrasts on content metrics use only inputs that parse under both conditions (`paired_on = both_parsed`), and the count is reported.

### Check 1: replication (do this first)

Open `format_control_replication.csv`, and the replication section of `format_control_summary_excluding_gemma.md`.

Qwen, Llama, and Mistral reproduce the archive. Their free-JSON parse rates stay within a few points of the archived rates, parse agreement is high, and most response texts are identical. Small disagreements are expected: vLLM and the archived Hugging Face `generate` path can diverge after some tokens.

Gemma 3 4B does not reproduce the archive. Identical text is zero on every dataset, the new parse rate collapses, and most answers hit the 4,096-token cap under free JSON, constrained JSON, and YAML. The answers follow the archived opening for a short stretch and then degenerate into repetition and characters from other scripts. The prompts match the archive on every paired input. This is a failed generation, so it is not evidence that Gemma cannot write JSON. The archived Hugging Face Gemma run parses.

The likely source is the Gemma-only RoPE flatten in `run_review_experiments.py`. vLLM 0.10.1.1 rejects Gemma 3's nested RoPE config, and the script replaces it with one global scaling factor. The decode-stream reset is a separate patch: it stops this vLLM release from discarding a completion when `tokenizers` 0.22 lengthens an invalid-UTF-8 error. It does not choose the next token. These runs keep sampling until the cap, so that reset does not explain the strings.

What to write:

- Report the failure in a replication table filled from `format_control_replication.csv`, and say in the methods that Gemma is excluded from the format-control comparison. The sentence to retire is the one that says the decode-stream reset left the prompts, greedy decoding, and token cap unchanged and treats the rerun as comparable.
- Fill every format-control rate and contrast from `format_control_summary_excluding_gemma.md`. The `model = ALL` rows in `format_control_summary.md` include Gemma. Copying them makes free JSON look much less parseable than the three replicating models are, because Gemma's degenerate answers count as parse failures.
- Do not fall back to "compare Gemma's conditions with its own `json_free`." That baseline is the failed run, and constrained JSON and YAML fail in the same way. On DeepJSONEval, constrained decoding parsed none of Gemma's answers.
- Keep archived Gemma results. The prose-versus-JSON table and the prompting contrasts come from the Hugging Face runs.

### Check 2: read the contrasts

Open `format_control_summary_excluding_gemma.md`, section "Paired contrasts for those three models". The menu below only names a pattern. The resolved reading at the end of this section is what that file supports, and one sentence cannot cover all three datasets.

| What you see | What it means | Sentence for the paper |
| --- | --- | --- |
| `json_constrained` raises `parse_ok` to about 1.0, but `omission_rate`, `unsupported_path_rate`, `wrong_value_rate` change little (interval includes 0 or is small) | Constraining the format removes format failures; content failures remain | "Constrained decoding eliminated parse failures but left omission and unsupported-content rates essentially unchanged, so these failures are not artifacts of JSON syntax." |
| `yaml` content rates similar to `json_free` | Content failures do not depend on the serialization format | "Changing the serialization to YAML did not reduce omissions or unsupported content." |
| `yaml` or `json_constrained` content rates clearly lower | Part of the "content" failure was caused by the JSON format | "Part of the measured content loss is format-induced: under YAML, omission fell by X points." Pair with Analysis A (values lost while writing JSON). |
| `json_constrained` content rates clearly higher | Constraint harms content (known for some grammars) | "Forcing the schema increased wrong values, consistent with Lee et al. (2025)." |
| SchemaToJSON `yaml` has far fewer decode/parse failures than `json_free` | The double serialization (records as escaped JSON strings) is a JSON-specific burden | "Removing the escaped-string requirement removed most SchemaToJSON parse failures." |

Resolved reading, Gemma excluded:

| Dataset | What the three-model table shows | Sentence for the paper |
| --- | --- | --- |
| ARQA | Constrained JSON and YAML both raise parse success to nearly every answer. Omission and unsupported content barely move. Exact match stays at zero. | "On ARQA, constrained JSON and YAML removed nearly all parse failures, while omission and unsupported-content rates barely changed." |
| DeepJSONEval | Free JSON already parses for nearly every answer and matches the archive. Constrained JSON raises schema validity and exact match and lowers omission and unsupported content. Wrong values rise by a small amount. YAML does the opposite on content: omission and unsupported content rise, and exact match falls. | "On DeepJSONEval, constrained decoding reduced omission and unsupported content, whereas YAML increased both. The format therefore changes the measured content on this dataset." |
| SchemaToJSON | Constrained JSON raises parse success. Omission, unsupported content, and wrong values barely move, and exact match among parsed answers is unchanged. YAML lowers exact match and raises wrong values. Record-decode failures are lower under YAML. | "On SchemaToJSON, constrained JSON removed parse failures without a clear change in omission or wrong values. YAML lowered exact match and raised wrong values, and it removed most record-decode failures." |

Do not write that content failures are unchanged on every dataset. That sentence fits ARQA, and it fits SchemaToJSON under constrained JSON. It is false for DeepJSONEval, and it is false for SchemaToJSON under YAML. The paper's claim is a measured split between format-bound and format-sensitive failures, stated per dataset.

### Known quirk to footnote

5 of the 263 DeepJSONEval gold answers fail their own JSON Schema (a required field is missing in the gold: rows `deepjson_102`, `141`, `152`, `153`, `181`). Under schema-constrained decoding the model must produce those fields, so these 5 rows cannot exactly match the gold under `json_constrained`. This affects at most 1.9% of DeepJSONEval inputs; mention it in a footnote to the format-control table.

## Step 3: put the numbers into the paper

Take format-control numbers from `format_control_summary_excluding_gemma.md`. Take prose-versus-JSON numbers from `prose_vs_json_by_model.csv`, which still includes archived Gemma. Document 05 lists exactly which table each number goes into. Then fill the `[[...]]` placeholders in documents 05 and 07.

Commit the results together with the writing instructions and the scorer change that produced them. The instructions are documents 02 through 07, the writing-rules skill, and this file.

```powershell
git add reports/review_response analysis/format_control.py tests/test_format_control.py tests/test_review_runner.py .cursor/skills/paper-writing-rules/SKILL.md
git commit -m "Add format-control results and exclude the failed Gemma rerun"
git push origin codex/eacl-revision
```
