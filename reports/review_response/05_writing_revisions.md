# 05: Writing revisions, section by section

Goal: fix every writing comment and bring the paper to the full 8 pages. Work on a copy of the LaTeX source (`acl_latex_anon (1).tex` in Downloads, or your current version).

How to use this document:

- Each edit says **Find** (text to search for in the `.tex` file), **Replace with** (LaTeX), and **Why** (the reviewer comment it answers).
- `[[...]]` marks a number that comes from `reports/review_response/results/` after document 03. Fill it from those files only.
- Before you start, do document 06 so the writing rules are active if an LLM helps you edit.
- Keep the edits to document 04 (framing, new experiment, commercial discussion) in mind. This document refers to them by name.
- When editing Section 5.4, use the Gemma wording in document 04, Edit 2. Report the vLLM rerun as a failed replication and keep Gemma out of the format-control claims.

## Note: Gemma vLLM rerun (exclude it from format-control claims)

Gemma 3 4B's format-control run did not reproduce the archived Hugging Face generations. Free-JSON prompts match on every input, the new answers follow the archived opening, and then the text degenerates. Most answers hit the 4,096-token cap under free JSON, constrained JSON, and YAML, so the low parse agreement is a failed generation. Qwen, Llama, and Mistral, on the same engine, reproduce the archived parse rates.

The run needed two Gemma-specific engine edits. vLLM 0.10.1.1 rejects Gemma 3's nested RoPE configuration, and the script flattens it to one global scaling factor. A decode-stream reset stops that release from discarding a completion when `tokenizers` 0.22 lengthens an invalid-UTF-8 error. The failed answers are long token sequences, so the reset does not explain them. Do not write that the reset left the rerun comparable to the archive.

Claims:

- Methods: the paragraph in document 04, Edit 2. Rates go in Table~\ref{tab:format-replication}, filled from `results/format_control_replication.csv`.
- Format-control tables and contrasts: `results/format_control_summary_excluding_gemma.md`. The `model = ALL` rows in `format_control_summary.md` include Gemma and make free JSON look worse than the three replicating models.
- Sentences: document 03, Check 2, one sentence per dataset. Constrained decoding lowers DeepJSONEval omission and unsupported content; YAML raises them. Do not say content failures are unchanged on every dataset.
- Archived Gemma stays. The prose-versus-JSON table and the prompting contrasts use the Hugging Face runs. Do not delete Gemma from those tables.

## The two rules behind every edit

1. **Every paragraph connects an idea to a method or a result.** Each claim in the introduction points to the section or table that supports it. Each results paragraph starts from a table and says what it means.
2. **Numbers live in tables; prose interprets.** A results paragraph cites a table and states the direction and size in words ("roughly doubles", "barely changes"). It does not repeat the cells.

## Edit 1: abstract

**Why:** "loosely connected sentences with no transitions; the first and second sentences don't connect."

**Find:** the whole abstract, starting "Structured JSON generation requires more than".

**Replace with:**

```latex
Language models increasingly produce JSON for downstream software, yet a parseable object can still omit required fields, violate its schema, or contain unsupported values. A single validity or accuracy score cannot separate these failures, nor show whether they arise from the JSON format or from content generation. We therefore propose a diagnostic protocol that measures five failure families separately---completion, syntax, output envelope, schema non-conformance, and content fidelity---each with an explicit eligible set and per-opportunity rates. Applying it to 15,576 archived generations from four open-weight 4B--8B models, three benchmarks, and three prompting strategies, we find that prompting effects depend on both model and family: few-shot examples sharply increase syntax errors for two models but schema errors for a third. To test whether failures are specific to JSON, we regenerate the inputs under free JSON, schema-constrained JSON, and YAML for the three models whose vLLM runs reproduce the archive. [[Per-dataset format-control clause from document 03, Check 2. Do not say that omissions persist unchanged on every dataset.]] Values a model states correctly in prose are often lost or misplaced when the same model writes them as JSON. Structured-output evaluations should therefore report format-bound and content failures separately.
```

Check the transitions: problem, then why existing scores fail ("cannot separate"), then "We therefore propose", then "Applying it ... we find", then "To test whether", then "Structured-output evaluations should therefore". Replace the bracketed format-control clause with the per-dataset reading in document 03, Check 2. The "four open-weight models" earlier in the abstract refers to the archived protocol and still includes Gemma.

## Edit 2: introduction paragraphs 1 and 2 (merge)

**Why:** "the idea in paragraph 1 is duplicated in paragraph 2; merge them."

**Find:** from "Valid JSON can still omit required fields" to the end of the paragraph ending "under native unconstrained generation?"

**Replace with:** Edit 1 of document 04 (the framing paragraph), followed by:

```latex
Parseability alone cannot distinguish missing fields, structural non-conformance, and incorrect content. Richer structural metrics exist, such as STED and consistency scoring \citep{wang2025sted}, but they compare whole outputs and do not say which kind of failure occurred. We ask two questions: which failure families occur, and under which inputs, models, and prompts, when small open-weight models generate JSON without constraints; and which of these failures depend on the JSON format itself.
```

## Edit 3: introduction paragraph 3 and the contributions

**Why:** "the contributions bullets repeat the paragraphs above; edit word by word."

The fix is to divide the work. The paragraph states the setup in two sentences; the bullets state what is new and point to evidence. No sentence appears in both.

**Find:** the paragraph starting "To address this challenge, we present" through the end of the contribution bullets.

**Replace with:**

```latex
We study three benchmarks with different output specifications: an explicit JSON Schema (DeepJSONEval; \citealp{zhou2025deepjsoneval}), an implicit record grammar (SchemaToJSON; \citealp{bai2024schema}), and a fixed answer template grounded in financial documents (ARQA; \citealp{wang2026arqa}). Four open-weight models are each prompted three ways (Figure~\ref{fig:framework}). Our contributions are:

\begin{itemize}
\item \textbf{A diagnostic protocol} that scores each response on five concurrent failure families with explicit eligibility, so that unassessable outcomes are never counted as successes (Section~\ref{sec:framework}).
\item \textbf{Family-specific prompting effects}: across 36 conditions, few-shot prompting raises syntax failures for some models and schema failures for others, effects that a single error score would hide (Section~\ref{sec:results-prompting}, Table~\ref{tab:contrasts}).
\item \textbf{A format-control decomposition}: regenerating every input with free JSON, constrained JSON, and YAML for the three models whose reruns reproduce the archive, together with a within-response comparison of prose and JSON answers, separates format-bound failures from content failures that change with the format on some datasets and persist on others (Sections~\ref{sec:format-control} and~\ref{sec:results-format}, Tables~\ref{tab:format-control} and~\ref{tab:prose-json}).
\end{itemize}
```

Adjust the `\label` names to the ones in your file (search for `\label{` to see them). Add `\label{sec:results-prompting}` to Section 6.1 and `\label{sec:results-format}` to the new results subsection if they do not exist.

## Edit 4: related work (restructure)

**Why:** "unclear which parts concern JSON syntax versus the semantic problems." The reviewer suggested: "Most work has focused on syntactic validity ... Works that go beyond JSON syntax can be divided into X topics."

**Find:** the whole Section 2, from "\section{Related Work}" to the start of Section 3.

**Replace with:** (the content is the same set of papers, regrouped; check citation keys against your `.bib`)

```latex
\section{Related Work}

\paragraph{Syntactic validity.}
Most work on structured generation targets syntactically valid output. Grammar-constrained decoding, regular-expression masks, and prefix-constrained sampling enforce syntax at inference time \citep{shen2025slot}, and training-time methods such as JsonTuning expose structure during instruction tuning \citep{gao2025jsontuning}. Evaluations in this line report parseability: \citet{neveditsin2025clinical} find that JSON gives the highest parse rate for clinical attribute extraction with small models and that longer documents parse less often. Parseability, however, says nothing about whether the parsed object is complete or correct.

\paragraph{Beyond syntax.}
Work that goes beyond syntax falls into three topics. \textit{Schema conformance and design:} constrained decoding covers real-world schemas poorly because of context-sensitive constraints and token misalignment \citep{lee2025goodenough}; PARSE rewrites schemas so that models extract more reliably \citep{shrimal2025parse}; and patch-based editing stabilizes updates to existing JSON \citep{duanis2025whisperer}. \textit{Content fidelity:} structured outputs can be well formed yet hallucinated, especially as schemas evolve \citep{hasan2026structhallu}; retrieval reduces such hallucination \citep{bechard2024reducing}; models handle dates and numbers better than categorical fields that need interpretation \citep{li2026whofails}; and multimodal extraction shows schema echoing and under-extraction \citep{barzelay2026varex}. \textit{Evaluation metrics:} STED and consistency scoring compare outputs by semantic tree edit distance \citep{wang2025sted}. On format choice, \citet{narvekar2025format} compare JSON, YAML, and plain text as \emph{input} formats; we vary the \emph{output} format.

\paragraph{Our position.}
We measure syntactic and beyond-syntax failures side by side for the same responses, with explicit eligibility, and test which of them depend on the output format. This complements whole-output similarity metrics such as STED with per-family diagnostics.
```

## Edit 5: datasets section (numbers into a table)

**Why:** "describe datasets in tables, not prose with numbers."

**Step 5a.** Replace Table 1 with this expanded table. The numbers come from the dataset files (computed by the project scripts; they match the current prose).

```latex
\begin{table*}[t]
\centering\small
\begin{tabular}{lllrrrr}
\toprule
Dataset & Task & Output specification & Raw & Used & Depth & Gold length (median / max) \\
\midrule
SchemaToJSON & Table extraction, materials science & Implicit record grammar & DisCoMat train & 500 & 3 & 1,731 / 36,918 \\
DeepJSONEval & Nested extraction from text & Per-instance JSON Schema & $\approx$2,100 & 263 & 3--7 & 447 / 987 \\
ARQA & Grounded financial QA & Fixed answer/claims template & 2,500 & 535 & 6 & 1,163 / 2,897 \\
\bottomrule
\end{tabular}
\caption{Benchmarks. Raw: source size before filtering; Used: evaluated inputs. Depth: nesting depth of gold targets. Gold length in characters of compact JSON. SchemaToJSON targets have a median of 25 cell records and 240 escaped quotes. Over 88\% of DeepJSONEval instances require arrays of nested objects and over half use enumerations.}
\label{tab:datasets}
\end{table*}
```

If page space is tight, use `table` instead of `table*` and drop the Task column.

**Step 5b.** Shorten the three dataset subsections to the qualitative description and the selection rule, without numbers. Replacement text:

```latex
\subsection{SchemaToJSON}
SchemaToJSON extracts records from scientific tables in materials science. Given a table, supplementary text, and parallel arrays of target-cell coordinates, the model returns cell indices zipped with records, each record serialized as an escaped JSON string. We use the DisCoMat subset and sample clean instances from the training split. It is our most demanding benchmark for serialization, because every record must be escaped inside a string (Table~\ref{tab:datasets}).

\subsection{DeepJSONEval}
DeepJSONEval asks for nested JSON that satisfies a per-instance JSON Schema. We keep English source texts only. Schemas vary widely in depth and frequently require arrays of objects and enumerations, which stresses schema conformance.

\subsection{ARQA}
ARQA answers questions over corporate annual reports with a fixed answer/claims/evidence template that cites table cells and text spans. We keep instances with a valid gold target. The archive provides no formal JSON Schema, so the template is checked retrospectively; limited checks of table identifiers and exact snippets against recovered context supplement strict gold matching but do not establish claim truth.
```

## Edit 6: results numbers into tables

**Why:** "all numbers in tables; prose explains and does not repeat numbers."

Work through this list. For each item: put the numbers in the named table, then rewrite the sentence so that it interprets.

| Section | Numbers now in prose | Move to | Replacement sentence (interpretation only) |
| --- | --- | --- | --- |
| 5.3 | 15,576 responses; ARQA 6,420; SchemaToJSON 6,000; DeepJSONEval 3,156 | Table 2: add a column "Responses" | "The 36 conditions yield the response counts in Table~\ref{tab:families}." |
| 5.3 | 457 output-limit hits (452, 4, 1) | Table 2: add a column "Cap hits" | "Output-limit hits concentrate in SchemaToJSON (Table~\ref{tab:families}), so the cap may affect its rates." |
| 5.3 | 3,894 Qwen responses | Keep as text without the number | "A historical audit found no reasoning tags in any retained Qwen response." |
| 5.3 | 230 audited outputs, 115 unassessable, 180 subset, completion F1 1.000 on four cases | Table 3 caption | "Agreement is high for all families (Table~\ref{tab:audit}); completion rests on very few positive cases." |
| 6.1 | All contrast values and intervals (71.48, 56.27, −0.38, 87.79, 6.46 ...) and pair counts 75/115/262/170 | **Move Table 5 from the appendix into Section 6.1** (it already holds them) | See the paragraph below. |
| 6.2 | Parseability 5,741/6,420, 2,611/3,156, 4,914/6,000 | Table 2: add a column "Parseable" | "Most responses parse, but parseability differs by benchmark (Table~\ref{tab:families})." |
| 6.2 | SchemaToJSON 2,988 responses, 31,740 of 70,040 records (45.3%) | New Table "Dataset-specific diagnostics" (below) | "Even among decodable SchemaToJSON answers, nearly half of expected records lack a matching output record (Table~\ref{tab:dataset-diag})." |
| 6.2 | ARQA 6,362/4/54, 599 template failures, 5,142 template-valid, 4,005 flagged, 0 exact | Same new table | "ARQA answers usually follow the template, but most template-valid answers carry a flagged identifier or snippet mismatch, and none matches the gold exactly (Table~\ref{tab:dataset-diag})." |
| 6.3 | All Spearman ρ values and intervals | New Table "Associations" (below), or reference Appendix Figure 2 | See the paragraph below. |
| App. B | Envelope sensitivity: 2,582/3,652/5,741 etc. | Small appendix table | "Parse counts rise sharply with each extraction step (Table~\ref{tab:envelope})." |

**New Section 6.1 paragraph** (after moving Table 5 into the main text as `\label{tab:contrasts}`):

```latex
Prompting effects depend on the model and on the failure family (Table~\ref{tab:contrasts}). On DeepJSONEval, few-shot prompting sharply increases syntax failures for Qwen and Llama, whereas Gemma's syntax rate barely changes and its schema failures rise steeply instead; Mistral shows a small syntax increase whose interval reaches zero. A single aggregate error score would average these opposite patterns away. Schema and content contrasts are conditional on answers being assessable under both prompts, so they describe different subsets per model and are not unconditional semantic failure rates.
```

**New dataset-specific diagnostics table** (fill from the numbers listed in the table above; they are already in the current paper):

```latex
\begin{table}[t]
\centering\small
\begin{tabular}{llr}
\toprule
Dataset & Diagnostic & Count \\
\midrule
ARQA & Complete / incomplete / unknown & 6,362 / 4 / 54 \\
 & Parseable, template check failed & 599 of 5,741 \\
 & Template-valid, identifier or snippet flag & 4,005 of 5,142 \\
 & Exact gold match & 0 of 5,741 \\
SchemaToJSON & Expected records without match & 31,740 of 70,040 \\
 & (responses with decodable records) & 2,988 \\
\bottomrule
\end{tabular}
\caption{Dataset-specific diagnostics over all models and prompts. Checks are retrospective and do not establish semantic correctness.}
\label{tab:dataset-diag}
\end{table}
```

**New associations table and paragraph** for Section 6.3 (the values are in the current paper's prose):

```latex
\begin{table}[t]
\centering\small
\setlength{\tabcolsep}{4pt}
\begin{tabular}{lccc}
\toprule
Pair & ARQA & DeepJSON & SchemaToJSON \\
\midrule
Length / syntax & .018 [.001, .036] & .105 [.070, .139] & .195 [.151, .242] \\
Depth / schema & -- & .214 [.175, .253] & -- \\
Keys / missing paths & .138 [.093, .183] & .066 [.016, .111] & .396 [.364, .430] \\
\bottomrule
\end{tabular}
\caption{Spearman $\rho$ with input-cluster bootstrap 95\% intervals. Dashes: undefined (no formal schema, or constant depth).}
\label{tab:assoc}
\end{table}
```

```latex
All three associations are positive where defined, but their strength differs by benchmark (Table~\ref{tab:assoc}). Gold length relates only weakly to syntax failure except in SchemaToJSON, whose long targets also require heavy escaping; the two cannot be separated here. Deeper DeepJSONEval targets fail their schema more often, and more keys go with more missing gold paths, most strongly in SchemaToJSON. Within single conditions, the length--syntax direction varies, whereas the key--path direction is consistent (Appendix Table~4). These are associations without causal identification.
```

## Edit 7: page budget (reach 8 full pages, not more)

The paper is about 2/3 page short. Estimated changes:

| Change | Pages |
| --- | --- |
| New Section 5.4 text (document 04, Edit 2) | +0.25 |
| Format-conditions table | +0.10 |
| New Section 6.x: format-control table, prose-JSON table, interpretation paragraph | +0.45 |
| Commercial-models discussion paragraph | +0.10 |
| Table 5 moved into the main text | +0.15 |
| Associations table and dataset-diagnostics table | +0.20 |
| Expanded dataset table | +0.05 |
| Numbers removed from prose; intro merge; shorter dataset subsections | −0.45 |
| **Net** | **about +0.85** |

This slightly overshoots the available 0.67 page. Compile after all edits, then adjust in this order until the last line of Section 7 (Conclusion) sits at the bottom of page 8:

1. Too long: move the associations table back to the appendix (keep the paragraph, cite Appendix Figure 2). That saves about 0.1.
2. Still too long: move the format-conditions table to the appendix and keep its content in the Section 5.4 prose. That saves about 0.1.
3. Too short: move the conditional reliability funnel (Appendix Figure 3) into Section 6.2.

## Edit 8: final consistency pass

Search the `.tex` file for each item and fix it:

- [ ] "unconstrained": the title and abstract may no longer be accurate, since one condition is constrained. Use "native" or "free" for the archived runs, and keep "unconstrained" only where it means the archived runs.
- [ ] "does not test whether constrained decoding": delete (document 04, Edit 5).
- [ ] Every table has a `\label` and is referenced in the text, and every number in results prose also appears in a table.
- [ ] Section 1 contributions point to sections and tables that exist.
- [ ] Limitations mention the format-control caveats (document 04, Edit 5).
- [ ] Section 5.4 uses the Gemma wording in document 04, Edit 2, and Table~\ref{tab:format-replication}. It does not say the decode-stream reset left the rerun comparable to the archive.
- [ ] Appendix A: add the YAML template (copy from `pipeline/prompts/prompting_review.md`, DeepJSONEval section) and one sentence: "Free and constrained JSON reuse the zero-shot template verbatim."
- [ ] Appendix: add the paired format-control contrast table (`\label{tab:format-contrasts}`) from `results/format_control_summary_excluding_gemma.md`, the three-model contrast section. Do not copy `model = ALL` from `format_control_contrasts.csv`.
- [ ] The replication table includes Gemma and states that Gemma is excluded from the format-control results. Archived Gemma rows stay in the prose-versus-JSON table and the prompting contrasts.
