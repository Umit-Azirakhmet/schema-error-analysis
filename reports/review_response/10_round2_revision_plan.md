# Round-2 revision plan

**What this is.** A work order for the second revision pass on `eacl_submission_revised.pdf`. It turns the assessment in [09](09_revision_assessment_brief.md) and the follow-up evidence checks into tasks that can be handed off. Each task says why, what to do, and when it is done.

**Baseline.** The `.tex` source that produced `eacl_submission_revised.pdf`, plus its `custom.bib`. Work on a versioned copy. Label and citation keys below follow [08](08_final_submission_plan.md) (`fig:pipeline`, `tab:family-rates`, `tab:detector-audit`, `sec:results-performance`, `sec:format-control`, `sec:results-format`, `tab:format-control`, `tab:prose-json`, `shen_slot`, `hasan_structhallu_drift`, `lee2025good`). Check each against the source before use.

**Ground rules.**

- Every new number comes from a file this plan produces or an existing results file. Use `[[placeholder]]` until it exists.
- The writing skill (`.cursor/skills/paper-writing-rules/SKILL.md`) applies to all text, including the rule added in task A4.
- Do not change archived results. New analyses add files; they do not overwrite archived ones.

## Summary of decisions

| # | Decision | Why |
| --- | --- | --- |
| 1 | Restore dataset citations; add model and vLLM citations | The revision dropped the benchmark references that the previous version had. A reviewer will flag this first. |
| 2 | State the format experiment as the answer to "is this about JSON?" | The evidence exists, but the introduction never asks the question. |
| 3 | Rewrite §6.4 around **syntax-only versus schema constraints** | Syntax-only constraints (ARQA, SchemaToJSON) improve parsing but leave content among parsed answers unchanged. Schema constraints (DeepJSONEval) remove structural failures, while wrong values rise slightly. This is the sharpest finding, and the paper does not state it. |
| 4 | Report **YAML root wrapping** as its own structural failure | 178 of 732 parsed DeepJSONEval YAML answers wrap the object under one extra key (173 use the schema `title`). The comparable figures are 25 of 744 for free JSON and none for constrained JSON. This produces the matched +15.6 / +15.9 point rise in omissions and extra paths. The current text reads it as content loss. |
| 5 | Explain the few-shot effects with measured mechanisms | All 188 Qwen few-shot syntax failures parse after appending one `}`, and 88 of 148 Llama failures do. Gemma copies a demonstration's answer in 195 of 263 few-shot responses. |
| 6 | Disclose that the few-shot demonstrations are nearly fixed | `_get_few_shot_examples` resets `random.seed(42)` on every call, so almost every input gets rows 57 or 58, 12, and 140 or 141. |
| 7 | Test the Gemma rerun with the transformers version vLLM 0.10.1.1 was built for | The failed rerun used transformers 4.57.3 plus a hand-written RoPE patch. A 10-row test decides between re-including Gemma and keeping the exclusion with a stated reason. |
| 8 | Remove internal vocabulary ("legacy", "archive") and move audit detail to the appendix | These read like a project log, and "legacy" refers to a version the reviewers never saw. |

## Order of work

```
A (code, no GPU) ──► B (Gemma test, GPU ~1 h) ──► A2 rerun of analysis ──► C (writing) ──► D (response letter) ──► E (final checks)
         └─────────────── C1–C3, C7–C12 can start immediately ───────────────┘
```

Estimated effort: A 3–4 h, B 1–2 h (GPU under $5), C 6–8 h, D 1 h, E 2 h.

---

## A. Code and analysis (local, no GPU)

Run everything from the repository root in PowerShell after `$env:PYTHONPATH = "$PWD;$PWD/.revision-deps"`.

### A0. Commit the pending bootstrap fix

**Why.** `analysis/format_control.py` has an uncommitted change. It makes the bootstrap interval pair-weighted, consistent with the point estimate, as [08](08_final_submission_plan.md) requires. The results in the revised PDF may predate it.

**Do.** Run `python -m unittest tests.test_format_control`, then commit `analysis/format_control.py` together with the regenerated summary (A1 regenerates it).

**Done when.** The tests pass, and the intervals in the paper's Tables 13–15 match the regenerated files.

### A1. Reproducible model exclusion and root-wrapping sensitivity in `analysis/format_control.py`

**Why.** `format_control_summary_excluding_gemma.md` was produced by hand, so it cannot be regenerated. Root wrapping (decision 4) also needs its own measure.

**Do.**

1. Add `--exclude-models` (a list of model ids; default none). Excluded models are dropped from the review rows before scoring, but stay in the replication table. Add `--summary-name` so the output can be written as `format_control_summary_excluding_gemma.md`.
2. Add a `root_wrapped` flag per row. It is true when the parsed answer is a mapping with exactly one key, that key is not a top-level gold key, its value is a mapping, and that value shares at least one key with the gold. Record whether the key equals the DeepJSONEval schema `title`.
3. Add an `--unwrap-root` sensitivity mode. Before scoring a wrapped answer, replace it with its inner mapping. Write the results to `format_control_*_unwrapped.*`. Report `root_wrapped` as a format-bound measure in `by_condition` and in the contrasts.
4. Add unit tests:
   - A wrapped YAML answer is flagged, scores as full omission by default, and scores as exact under `--unwrap-root`.
   - An excluded model is absent from the contrasts but present in the replication table.

**Commands (expected outputs in `reports/review_response/results/`).**

```powershell
python -m unittest tests.test_format_control
python -m analysis.format_control --exclude-models google/gemma-3-4b-it --summary-name format_control_summary_excluding_gemma.md
python -m analysis.format_control --exclude-models google/gemma-3-4b-it --unwrap-root --summary-name format_control_summary_excluding_gemma_unwrapped.md
```

**Done when.**

- The regenerated restricted summary reproduces the revised paper's Table 6 within rounding, apart from interval changes from A0.
- The by-condition table shows DeepJSONEval `root_wrapped` at about 24% for YAML (178/732), about 3% for free JSON (25/744), and 0 for constrained JSON.
- The unwrapped file shows how much of the YAML omission and extra-path increase remains.

### A2. Few-shot mechanism analysis: new `analysis/few_shot_mechanisms.py`

**Why.** Decision 5 and the brief's "effects this large need a hypothesis".

**Do.** For each model's archived DeepJSONEval few-shot run, report:

| Column | Definition |
| --- | --- |
| `syntax_failures` | Responses that fail intended-answer parsing (same extraction as `format_control.parse_response`) |
| `fixed_by_one_closer` | Failures that parse after appending a single `}` or `]` |
| `copies_demonstration` | Responses whose whitespace-stripped text contains the first 200 characters of a demonstration's gold answer |
| `copies_and_schema_invalid` | Copies whose parsed object fails the current row's schema |
| `demonstration_sets` | Distinct demonstration triples across the 263 inputs, and the share of inputs with the most common triple |

Reconstruct the demonstrations exactly as `pipeline/src/generation.py` did: `random.seed(42)`, then `random.sample(other_indices, 3)`, with the current row excluded. Also compute the zero-shot values of `fixed_by_one_closer` and `copies_demonstration` as a baseline. Write `results/few_shot_mechanisms.csv` and `.md`, and add one unit test for the demonstration reconstruction.

```powershell
python -m analysis.few_shot_mechanisms
```

**Done when.** The file reproduces the counts below and adds the schema-invalid column.

| Model | Count reproduced |
| --- | --- |
| Qwen | 188 of 188 failures fixed by one closer |
| Llama | 88 of 148 failures fixed by one closer |
| Gemma | 195 of 263 responses copy a demonstration |
| All | Most common demonstration triple covers 122 of 263 inputs |

### A3. Runner: make the Gemma test clean

**Why.** Decision 7. The RoPE patch should not be active in the diagnostic run.

**Do.**

1. In `pipeline/scripts/run_review_experiments.py`, add `--no-gemma-hotfix`, which skips `install_gemma3_rope_hotfix()`. Keep the detokenizer fix.
2. Record `gemma_rope_hotfix: true/false` in the manifest.
3. Add `pipeline/requirements-vllm-gemma.txt` containing `vllm==0.10.1.1` and `transformers==4.55.4`.

**Done when.** `python -m unittest tests.test_review_runner` passes, and a dry run with `--no-gemma-hotfix` works.

### A4. Writing skill: require explanations

**Why.** The "numbers in tables" rule was followed so strictly that the prose stopped explaining anything (brief, point 3).

**Do.** Add to `.cursor/skills/paper-writing-rules/SKILL.md`:

- **Rule 1 addition.** "After citing a table, give the reason or the most likely mechanism for every large effect, naming the evidence (for example 'all such failures parse once one closing brace is appended'). Direction words alone are not an explanation."
- **New rule: no internal vocabulary.** Do not write "legacy". Write "original runs" rather than "archive" or "archived" where a reader would not know what the archive is. Define "eligible", "unassessable", "opportunity-normalized", and "envelope" once in plain words at first use.
- **Checklist.** Add "Each large effect has a stated mechanism or an explicit 'cause untested'" and "No 'legacy'; 'archive' appears only where defined."

Sync the untracked `.agents/skills/paper-writing-rules/SKILL.md` copy so it matches byte for byte.

---

## B. Gemma rerun test (RunPod, about 1 hour)

Follow [01](01_runpod_setup.md) for the pod (A100 80GB, CUDA 12.8 or later). Use a **separate** environment so the other models' setup is not disturbed.

**B1. Install and pull the code** (after A3 is pushed):

```bash
cd /workspace && git clone -b codex/eacl-revision https://github.com/Umit-Azirakhmet/schema-error-analysis.git
cd schema-error-analysis
python -m venv /workspace/venv-gemma && source /workspace/venv-gemma/bin/activate
pip install --upgrade pip && pip install -r pipeline/requirements-vllm-gemma.txt pandas pyyaml huggingface_hub hf_transfer
export HF_TOKEN=hf_YOUR_TOKEN HF_HOME=/workspace/hf_cache HF_HUB_ENABLE_HF_TRANSFER=1
python -c "import vllm, transformers; print(vllm.__version__, transformers.__version__)"
```

You should see `0.10.1.1 4.55.4`.

**B2. Ten-row test, no RoPE patch:**

```bash
python pipeline/scripts/run_review_experiments.py --model google/gemma-3-4b-it --conditions json_free \
  --max-rows 10 --no-gemma-hotfix --output-dir pipeline/outputs_review_gemma_test
for d in arqa deepjsoneval schematojson; do
  python -c "import json,sys; rows=[json.loads(l) for l in open(sys.argv[1]) if l.strip()]; print(sys.argv[1].split('/')[-2], 'stop', sum(r['finish_reason']=='stop' for r in rows), 'of', len(rows)); print(rows[0]['raw_response'][:300])" pipeline/outputs_review_gemma_test/${d}_gemma-3-4b-it_json_free/responses.jsonl
done
```

**B3. Decision gate.**

| What you see | Meaning | Next step |
| --- | --- | --- |
| Most rows end with `stop` and the text is a JSON object | The failure came from the version mismatch or the patch | B4: full Gemma rerun |
| Rows hit the cap with repeated or garbled text | The failure is elsewhere (engine or model) | Stop. Keep the exclusion, and use the "cause untested" wording in C5. Record the B2 result in `results/gemma_rerun_test.md`. |

**B4. Full Gemma rerun (only if B3 passes).** Move the failed runs aside so they are kept for provenance and not resumed:

```bash
mkdir -p pipeline/outputs_review_gemma_failed
mv pipeline/outputs_review/*gemma-3-4b-it* pipeline/outputs_review_gemma_failed/
python pipeline/scripts/run_review_experiments.py --model google/gemma-3-4b-it --no-gemma-hotfix
python pipeline/scripts/check_review_outputs.py
tar -czf /workspace/gemma_rerun.tgz pipeline/outputs_review/*gemma-3-4b-it* pipeline/outputs_review_gemma_failed
```

Download and extract on the PC as in [02](02_rerun_format_control.md), step 6. Then rerun A1 **without** `--exclude-models`. If Gemma now replicates (parse rates within a few points of the original runs), the four-model summary becomes the main source, and the three-model summary becomes a robustness check.

**Done when.** `results/gemma_rerun_test.md` states the outcome, and every format-control table in the paper names the models it pools.

---

## C. Writing changes

Tasks are ordered by reviewer impact. Each gives the location in the revised PDF.

### C1. Citations (highest priority)

**Where.** §1 setup paragraph, §4 (each subsection), §5.1 model list, §5.4 (vLLM).

**Do.** Add these entries to `custom.bib`, taking BibTeX from the ACL Anthology, arXiv, or the publisher. Do not type fields by hand. Cite each at first mention.

| Item | Source to fetch |
| --- | --- |
| SchemaToJSON | Bai et al. 2024, "Schema-driven information extraction from heterogeneous tables", Findings of EMNLP 2024 (cited in the earlier draft) |
| DeepJSONEval | Zhou et al. 2025, arXiv 2509.25922 (cited in the earlier draft) |
| ARQA | Wang and Balloccu 2026, EACL Industry Track (cited in the earlier draft) |
| DisCoMat | Gupta et al. 2023, "DiSCoMaT: Distantly supervised composition extraction from tables in materials science articles", ACL 2023 |
| Qwen3 | Qwen3 Technical Report, arXiv 2505.09388 |
| Gemma 3 | Gemma 3 Technical Report, arXiv 2503.19786 |
| Llama 3.1 | "The Llama 3 Herd of Models", arXiv 2407.21783 |
| Mistral 7B | Jiang et al. 2023, "Mistral 7B", arXiv 2310.06825 |
| vLLM | Kwon et al. 2023, "Efficient Memory Management for Large Language Model Serving with PagedAttention", SOSP 2023 |

**Done when.** The PDF reference list contains all nine, and the build log shows no undefined citations.

### C2. Introduction: pose the JSON question

**Where.** §1, first paragraph, after "...a separate evaluation question (Lee et al., 2025)."

**Insert.**

```latex
We study these failures in JSON because it is the most widely adopted format for model outputs that software consumes, not because every failure is specific to JSON. This raises the question of which failures belong to the format and which are general content failures that merely surface in it. We test this by constraining or changing the output format (Section~\ref{sec:results-format}).
```

Then shorten the existing sentence "We ask how failure families vary ..." to its first clause, so the question is not asked twice.

### C3. Abstract: fix the two jumps and the internal terms

**Where.** The abstract.

**Do.**

- Before the few-shot sentence, say what was varied: "...from four open-weight models under zero-shot, few-shot, and two-step prompting."
- Replace "readable structure" with "parseable structure", and "five concurrent failure families" with "five failure families that can co-occur".
- Replace "conditional schema errors" with "schema errors among parseable answers".
- Replace "In archived two-part responses" with "When models answer first in prose and then in JSON".
- Replace the constrained-JSON sentence to match C5: "Constraining output to valid JSON improves parsing without changing content errors among parsed answers, whereas constraining it to the schema also removes structural omissions."
- Run the skill's sentence-chain check.

### C4. §6.1: explain the few-shot effects (needs A2)

**Where.** §6.1 after the first sentence. Also add a disclosure to §5.2.

**Insert in §6.1** (fill from `results/few_shot_mechanisms.md`):

```latex
The mechanisms differ by model (Table~\ref{tab:few-shot-mechanisms}). Qwen's few-shot syntax failures are almost all one missing closing delimiter: [[188 of 188]] parse once a single brace is appended, so the content is intact and the object is closed too early. Llama shows the same pattern in [[88 of 148]] failures. Gemma instead copies a demonstration's answer in [[195 of 263]] responses, and [[N]] of these copies fail the current schema, which accounts for its rise in schema failures with little syntax change.
```

Keep the last clause only if `copies_and_schema_invalid` covers most of Gemma's schema failures. Otherwise write "which contributes to".

**Add to §5.2 (Few-Shot Prompting).**

```latex
Demonstrations were drawn with a fixed seed that was reset for every input, so nearly all inputs received the same three demonstrations (Table~\ref{tab:few-shot-mechanisms}).
```

Put the small mechanism table in the main text if space allows, otherwise in the appendix, with the §6.1 sentence pointing to it. Add the fixed-demonstration point to Limitations.

### C5. §6.4: rewrite around syntax-only versus schema constraints (needs A1, and B if done)

**Where.** All of §6.4, plus the Table 6 caption.

**Do.** Replace the three per-dataset paragraphs with this structure (fill from the regenerated summaries):

1. **Syntax-only constraints (ARQA, SchemaToJSON).** Parse success rises sharply. Among jointly parsed pairs, omission, unsupported paths, and wrong values do not change (the intervals include zero; Tables 13 and 15). Content failures here are not artifacts of JSON syntax. This paragraph is the direct answer to the reviewer.
2. **Schema constraints (DeepJSONEval).** Omissions and unsupported paths fall and exact match rises, but these are structural repairs: the schema forbids root wrapping and forces required keys. Wrong values rise slightly, consistent with forced fields being filled with incorrect values. Schema conformance and value fidelity therefore move separately.
3. **YAML.** It removes the escaped-record burden on SchemaToJSON, but on DeepJSONEval models often wrap the object under the schema title ([[root_wrapped share]] versus [[free JSON share]]). Unwrapping removes [[most / part]] of the omission increase (`*_unwrapped` files). Report root wrapping as a format-bound failure. Do not describe it as content loss.
4. **Prose versus JSON.** Keep the existing sentence on Table 7.

Add a `Root wrap` column to Table 6, or a footnote with the three DeepJSONEval values, and drop the ARQA `Exact` cells (C10). If B4 re-included Gemma, change the Table 6 caption to "pooled over four models" and move the three-model numbers to the appendix as a robustness check.

### C6. Commercial models: add why open-weight models matter

**Where.** §6.5 "Commercial structured-output modes", and one sentence in §1.

**Append to the §6.5 paragraph.**

```latex
Open-weight models remain worth studying in their own right: they can run locally on private data, cost less at scale, allow exact reproduction, and expose the decoder, which is what makes constrained generation possible to test at all.
```

**Add to the §1 setup paragraph.** "We study open-weight models, whose decoders can be constrained and whose runs can be reproduced."

### C7. Vocabulary pass

Apply across the whole PDF, including captions and the appendix:

| Term in revision | Replace with |
| --- | --- |
| "legacy" anything | Delete the passage, or say "an earlier, coarser flag" if it must stay (see C8) |
| "archive", "archived runs" | "original runs" (define once in §5.3: "the original Hugging Face generations") |
| "archived responses" in tables and captions | "original responses" |
| "envelope" | Keep as a family name; define at first use as "text outside the JSON answer" |
| "eligible set", "unassessable", "opportunity-normalized" | Keep; define each once in §3.1 in plain words |
| "Extra" (Table 6) | "Unsup." to match "unsupported paths" in the prose |

### C8. Move audit-log detail to the appendix

**Where.** §3.1 last sentence ("Legacy summed counts..."), §3.3 completion details and the legacy sentences, §5.3 "Qwen configuration audit" and "Independent-agent development audit", §6.2 Table 19 sentence, Appendix D "Legacy completion comparison" with Table 19.

**Do.**

- Keep one sentence each in the main text:
  - **Completion:** "Completion uses observable interruption evidence; ambiguous cases are recorded as unknown (Appendix D)."
  - **Qwen:** "Qwen's thinking mode was disabled; Appendix D records the configuration evidence and its limits."
  - **Audit:** see C9.
- Move the full paragraphs to Appendix D.
- Delete the legacy-comparison paragraph and Table 19 from the paper. If the comparison is still wanted, mention it in the response letter.

### C9. Independent-agent audit: say plainly who labelled

**Where.** §5.3 audit sentence, the Table 8 caption, Limitations.

**Main-text sentence.**

```latex
Detector agreement was checked against reference labels produced by independent LLM agents and adjudicated, not by human annotators; these reviews also informed detector revisions, so the agreement in Appendix Table~\ref{tab:detector-audit} is a development check, not a held-out evaluation.
```

Add to the Table 8 caption: "Completion precision and recall rest on four positive cases." Confirm the adjudicator description against `reports/eacl_revision/agent_review/README.md` and the phase-7 brief before finalizing.

### C10. ARQA exact match

**Where.** Table 6, Table 13 ("Exact, all"/"Exact, parsed" rows), Figure 2 final stage, §6.2.

**Do.**

- State once in §6.2: "Strict whole-object equality cannot separate conditions on ARQA, where no output matches its gold object, so we report path-level measures for ARQA."
- Replace the ARQA exact cells in Table 6 with "—" and a footnote.
- Drop the two exact rows from Table 13.
- Remove the final exact-match stage from Figure 2, or note in its caption that it is zero throughout.

### C11. Smaller fixes

- [ ] **Table 1.** Split "Source" into "Source split" (DisCoMat train / — / —) and "Raw size" (— / ≈2,100 / 2,500), and say in the caption what raw size counts.
- [ ] **§5.4 "Within-response comparison".** Move it to a new §5.5 "Prose–JSON comparison". It analyzes the original NL→format responses, not the rerun.
- [ ] **§5.2.** Tighten the prompting prose to the paper's current style. Remove "isolating its native ability to infer JSON requirements directly" and "to analyze how structural guidance influences error distributions".
- [ ] **§3.2.** Cut the 30-characteristic catalog to one sentence pointing to Appendix C. Keep only the three analyzed pairs in the main text.
- [ ] **Figure 1 caption.** Drop "unconstrained" ("Diagnostic analysis of the original generations"), since the paper now includes a constrained condition.
- [ ] **§6.3.** If space remains after C4 and C5, bring Figure 3 into the main text, because §6.3 relies on it entirely.

### C12. Related work: add the benchmarks and name the gap

**Where.** §2 "Syntactic validity" and "Our position".

**Do.**

- Check, then cite, JSON structured-output benchmarks in the syntax and schema paragraph: JSONSchemaBench (Geng et al. 2025, arXiv 2501.10868, "Generating Structured Outputs from Language Models: Benchmark and Studies") and StructEval (arXiv 2505.20139). Read each abstract before writing what it does. Write one clause each.
- Join the one-clause-per-citation sentences so that each paragraph makes one point.
- End "Our position" with the gap:

```latex
Prior evaluations report parseability, schema compliance, or content accuracy, typically one at a time and for a single output format. None measures, on the same responses, which failures disappear when the format is constrained or changed and which persist.
```

---

## D. Response letter

Update [07](07_response_to_reviewers.md):

- **Point 1 (JSON).** Use the syntax-only versus schema split from C5 as the central sentence, and mention root wrapping.
- **Point 2 (commercial).** Add the open-weight rationale from C6.
- **Point 3 (clarity).** Mention the explained few-shot mechanisms.
- **Additional changes.** Add a paragraph listing: restored citations; fixed-demonstration disclosure; Gemma status (re-included, or excluded with the B2 result); and audit-label provenance.
- Remove any promise the PDF does not show.

## E. Final checks (acceptance criteria)

- [ ] Clean build: no undefined citations or references, no duplicate labels.
- [ ] Main text ends on page 8; check the venue's limit in review mode.
- [ ] Skill checklist passes. Searching for "legacy" finds nothing. "archive" appears only where defined. Every large effect has a mechanism or "cause untested".
- [ ] Every number in Tables 3, 6, 7, 11–15, and the new mechanism table matches a file in `reports/review_response/results/`.
- [ ] Every table names the models it pools, and Gemma's status is consistent across abstract, §5.4, Table 6, Table 11, Limitations, and the letter.
- [ ] All new code is committed with passing tests (`python -m unittest tests.test_format_control tests.test_review_runner`), along with the regenerated results and `results/gemma_rerun_test.md`.

## Open decisions for the author

1. If the Gemma test fails, is the exclusion with a stated reason acceptable, or should the Gemma rerun use Hugging Face `generate` instead of vLLM (slower, about 20 GPU-hours, but the same engine as the original runs)?
2. Should the few-shot mechanism table go in the main text (stronger answer to "explain") or the appendix (saves space)?
3. Should Table 19 and the legacy comparison be dropped entirely, or kept as one appendix sentence?
