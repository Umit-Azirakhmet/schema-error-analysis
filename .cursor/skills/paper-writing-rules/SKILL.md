---
name: paper-writing-rules
description: Writing rules for the "Stress Testing Structured Outputs" ACL paper. Use whenever drafting, editing, rewriting, or reviewing any section of the paper, its LaTeX source, abstract, response letter, or captions.
---

# Paper writing rules

Apply every rule to any text written for the paper. After drafting, run the checklist at the end and fix each failure before returning the text.

## Rule 1: numbers live in tables, prose interprets

- Every result number (counts, rates, percentages, differences, intervals, correlations) appears in a table or figure.
- Results prose cites the table (`Table~\ref{...}`) and states direction and rough size in words: "roughly doubles", "barely changes", "rises steeply", "small but positive".
- Prose does not repeat table cells. If a sentence contains a result number, move the number into a table and rewrite the sentence.
- After citing a table, explain each large effect using the measured evidence for a likely mechanism. For example, say that the affected responses parse after one closing brace is appended. If the cause was untested, say so.
- Allowed in prose: the size of the setup (for example "1,298 inputs", "four models", "36 conditions", "4,096-token cap"), section and table numbers, and at most two headline numbers in the abstract.
- Never invent or estimate a number. Use a `[[placeholder]]` when the number is not yet in `reports/review_response/results/` or `reports/eacl_revision/`.

## Rule 2: every paragraph connects an idea to a method or a result

- Introduction claims point to the section or table that supports them.
- Method paragraphs say which question the method answers.
- Results paragraphs open with the finding, cite the table, then say what it means for the question.
- Bad: "We compute omission rates." Good: "To test whether omissions depend on the format, we compare omission rates across output conditions (Table~\ref{tab:format-control})."

## Rule 3: sentences connect

- Each sentence follows from the previous one. Use explicit transitions where the logic turns: "therefore", "however", "to test this", "as a result", "in contrast".
- Read the abstract sentence by sentence. Each must answer the question raised by the previous one: problem, why current evaluation fails, what we do, what we find, what follows.

## Rule 4: no duplication

- An idea appears once per section. If two paragraphs make the same point, merge them.
- Contribution bullets add information that the preceding paragraph does not contain: what is new and where the evidence is. They do not restate the paragraph.

## Rule 5: honest scope (this paper's specific constraints)

- Content measures are gold-match proxies. Never call them semantic accuracy or correctness.
- Associations are exploratory. Never write "causes", "drives", or "leads to" for them.
- Formal JSON Schema exists only for DeepJSONEval. ARQA uses a fixed template and SchemaToJSON an implicit record grammar; their checks are retrospective.
- The format-control experiment is zero-shot only and uses vLLM; the archive used Hugging Face generation.
- Format-control claims use Qwen, Llama, and Mistral. Gemma 3 4B's vLLM rerun did not reproduce the archived generations: answers follow the archived opening and then degenerate, and most hit the token cap under every condition. Fill format-control tables from `reports/review_response/results/format_control_summary_excluding_gemma.md`. Do not cite the `model = ALL` rows in `format_control_summary.md`; those pools include the failed Gemma run. Archived Gemma results from the Hugging Face runs, including the prose-versus-JSON table and the prompting contrasts, stay in the paper. Do not write that the decode-stream reset left the Gemma rerun comparable to the archive.
- Do not claim anything about proprietary or commercial models beyond what the cited sources and the constrained-JSON condition support.

## Rule 6: plain, precise wording

- Spell out terms at first use; do not invent abbreviations.
- Prefer short declarative sentences. One idea per sentence.
- Use the same name for the same thing throughout (for example always "constrained JSON", never alternating with "guided JSON").

## Rule 7: use terminology the reader can understand

- Use “original runs” after introducing the original Hugging Face generations. Use “archive” only where defined. Avoid project history terms such as “legacy.”
- At first use, define “eligible” as having the evidence required for a check, “unassessable” as lacking that evidence, “opportunity-normalized” as dividing by the number of items that could have failed, and “envelope” as text outside the JSON answer.

## Checklist (run before returning text)

- [ ] Search the draft for digits. Each result number is in a table, or the sentence is rewritten.
- [ ] Each results paragraph cites a table or figure.
- [ ] Each introduction claim points to a section or table.
- [ ] No two paragraphs in the same section make the same point.
- [ ] The abstract reads as a chain: each sentence follows from the one before.
- [ ] No "semantic accuracy", "causes", or claims about commercial models beyond the evidence.
- [ ] Format-control numbers come from `format_control_summary_excluding_gemma.md`. Gemma's vLLM run is reported as a failed replication and is absent from those claims.
- [ ] Every `[[placeholder]]` is either filled from a results file or listed for the author.
- [ ] Each large effect has a stated mechanism or an explicit “cause untested.”
- [ ] “Legacy” is absent. “Archive” appears only where defined.
