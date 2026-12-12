# Revision Assessment Brief

Assessment of `eacl_submission_revised.pdf` against the official review by Olga Zamaraeva ("Requires careful editing, but interesting!", 03 Dec 2026), plus independent feedback on the paper.

## Summary

The revision handles most of the reviewer's concrete writing requests well. It does less on their main concern, which was whether this problem is really about JSON. Working through the cuts also created a new problem: much of the prose is now so compressed and full of internal labels that it may hurt clarity, which was the reviewer's first complaint.

## Against the reviewer's points

| Reviewer point | Status |
|---|---|
| Numbers in tables, not prose | Addressed. No result numbers found in Section 6 prose. |
| Dataset numbers in a table | Addressed with Table 1, though one column has a problem (see below). |
| Intro paragraphs duplicated; bullets repeat the text | Mostly addressed. Each bullet now points to new evidence in a section or table. |
| Related work: split syntax from semantic work | Addressed structurally ("Syntactic validity", "Beyond syntax", "Our position"), but it's thin. |
| Abstract reads as loosely connected sentences | Much better, but two jumps remain. |
| 2/3 page short | Addressed. The main text now runs to roughly page 7.5, and the Conclusion ends in the first column of page 8. |
| "Is this really about JSON?" | Partly addressed. The evidence is there but never stated as the answer. |
| "Solved in commercial models" | Partly addressed, with one short Discussion paragraph and a footnote. |

### The JSON question is the biggest missed opportunity

The format-control experiment is a direct answer to this reviewer. You change the format (free JSON, constrained JSON, YAML) and see which failures move and which stay. Parse failures respond to format, while omissions on ARQA barely move under constraints. That is the clean "format-bound versus content" split the reviewer asked for, and the new title even says it. But the introduction never poses the question that way.

Suggested framing sentence for the introduction:

> Which structured-output failures are specific to JSON, and which are general content failures that merely surface in JSON? We test this by changing or constraining the output format (Section 6.4).

This also matches the reframing the reviewer suggested themselves ("you study omissions, hallucinations etc., in the domain of JSON generation").

### Commercial models

The current paragraph argues that content checks still matter once structure is enforced, which is good. It never says why open-weight models deserve study in their own right: local and private deployment, cost, reproducibility, and access to the decoder for constrained generation. The reviewer explicitly said that discussion would resolve the point. One or two sentences in the introduction would do it.

### Abstract: remaining jumps

- Sentence 4 ("Few-shot prompting sharply increases...") arrives before the abstract says that prompting strategies were varied at all.
- "Conditional schema errors" and "archived two-part responses" are internal terms that a reader can't decode from the abstract.
- "Readable structure" should probably be "parseable structure", and "five concurrent failure families" reads oddly.

### Related work

It is now correctly organized but reads as one clause per citation. "Our position" doesn't name a gap in prior work. Also check whether JSON structured-output benchmarks such as JSONSchemaBench or StructEval belong in the syntax/schema paragraph. A reviewer in this area will expect them.

## Independent feedback, by priority

1. **Datasets and models have no citations.** Section 4 doesn't cite SchemaToJSON, DeepJSONEval, ARQA, or DisCoMat, and Section 5 cites none of the four models (Qwen3, Gemma 3, Llama 3.1, Mistral) or vLLM. None of these entries exist in the repository's `.bib` files. A reviewer will flag this immediately, so fix it first.

2. **Internal project vocabulary has leaked into the paper.** "Legacy" (legacy flags, legacy summed counts, legacy leaf diagnostics), "archive" and "archived" (used constantly), "envelope", "eligible set", "unassessable", and "opportunity-normalized" are terms from the revision process. "Legacy" is the worst: it refers to an earlier version reviewers never saw, so it should go. Table 19 and the legacy-comparison paragraph probably belong in the response letter, not the paper.

3. **The prose explains too little now.** The reviewer said prose should *explain* results. Several paragraphs now only give direction words ("most intended answers parse", "many expected records lack a match"). Table 3 shows few-shot raising Qwen's syntax failure rate by about 71 points and Gemma's schema failure rate by about 88 points. Effects that large need a hypothesis: schema echoing, the demonstrations' escaping style, or continuing past the object. Right now the paper reports the effects and moves on.

4. **The caveats crowd out the contribution.** The main text includes the Qwen configuration audit, the independent-agent audit, the completion-state rules, and the extraction-priority rules. Each is defensible, but together they make Sections 3 and 5 read like an audit log. Move most of this to the appendix and keep one sentence each in the main text.

5. **The independent-agent audit invites skepticism.** "Agent reviews informed detector revisions" and agreement against "frozen adjudicated labels" don't say who adjudicated. If LLM agents produced the reference labels, say so plainly and present it as a limitation. A perfect precision and recall score of 1.000 on completion with four positive cases will draw attention.

6. **Some metrics give no signal.** ARQA exact match is 0 everywhere (Tables 5 and 6, and the final stage of Figure 2), and its content mismatch is 5,741/5,741. Reporting metrics that can't separate conditions weakens the content story on ARQA. Either replace them with a softer measure or say up front that strict matching cannot separate conditions on ARQA, and drop it from Figure 2.

7. **The Gemma replication failure creates a credibility gap.** In Table 11, Gemma's archived parse rates are near 95-100%, while the rerun is near 0-2%. A reviewer will ask which run is right and whether the archived Gemma results, including the large few-shot schema effect, can be trusted. Add one sentence on why the archived Hugging Face generations are still trustworthy.

8. **Smaller issues:**
   - Table 1's "Source" column mixes a dataset name ("DisCoMat train") with counts ("≈2,100", "2,500") and doesn't say what the counts are.
   - Table 6 says "Extra" while the prose says "unsupported paths". Use one name.
   - The "Within-response comparison" method sits under Section 5.4, the format-control setup, but it analyzes the archived responses.
   - Section 6.3's claims rest entirely on Figure 3 and Table 9, both in the appendix. The remaining space could bring Figure 3 into the main text.
   - Section 5.2's prompting prose ("isolating its native ability...") is in an older, wordier style than the rest of the paper.
   - Section 3.2 catalogs 30 characteristics, but only three pairs are analyzed, so the catalog feels left over from an earlier version.

## Overall

On the reviewer's literal checklist, this is a solid revision. To turn a borderline reviewer into a supporter, three changes matter most, and all are cheap and target what reviewers notice first:

1. Add the dataset, model, and vLLM citations.
2. State the format-control experiment as the answer to the JSON question.
3. Strip out the internal vocabulary.
