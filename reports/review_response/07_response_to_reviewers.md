# 07: Response to the reviewer (draft)

Fill `[[...]]` from `reports/review_response/results/` after document 03, and section or table numbers after compiling the revised paper. Keep the tone factual and brief.

---

We thank the reviewer for the careful reading and the constructive suggestions. We are glad the framework and error taxonomy were found interesting and potentially applicable beyond our setting. Below we respond point by point; changes in the manuscript are summarized after each response.

**1. "Not convinced that the problem has something to do with JSON specifically. Hallucinated content, omissions ... are general problems."**

We agree that omissions and unsupported content are general generation failures, and we have reframed the paper accordingly. We now study structured-output failures in JSON because it is the most widely adopted output format for machine consumption, as the reviewer suggested. We separate failures bound to the format (syntax, escaping, envelope, schema structure) from content failures that a structured target makes measurable field by field.

To test which failures depend on JSON rather than assuming it, we added a format-control experiment (new Section [[5.4]], Table [[X]]). We regenerated all 1,298 inputs under free JSON, grammar-constrained JSON, and YAML. Qwen, Llama, and Mistral reproduce the archived free-JSON run. Gemma 3 4B's vLLM run does not: its answers degenerate and most hit the token cap, so we exclude it from this comparison and report that failure separately (Table [[R]]). [[Per-dataset result from document 03, Check 2. On ARQA, constrained JSON and YAML remove parse failures while omission and unsupported content barely change. On DeepJSONEval, constrained decoding lowers omission and unsupported content, and YAML raises them. On SchemaToJSON, constrained JSON raises parse success without a clear content change, while YAML lowers exact match. Do not write that content failures are unchanged on every dataset.]]

We also added a within-response analysis (Table [[Y]]). In the archived two-part responses, where a model first answers in prose and then in JSON, 16.6% of the gold values that a model stated correctly in prose were wrong, misplaced, or missing in its own JSON, and about half of these were placed at the wrong path. Producing the structure therefore introduces content errors of its own. The revised paper reports both findings: content failures that persist across formats, and content loss introduced by the format.

*Changes:* new framing paragraph (Section 1); new Sections [[5.4]] and [[6.x]]; Tables [[X]], [[Y]]; revised title [[if changed]]; limitations updated.

**2. "... which, furthermore, are practically solved in the commercial models."**

We added a discussion paragraph (Section [[6.4]]). Commercial structured-output modes constrain decoding to a supplied schema. This guarantees the format-bound families (syntax, envelope, schema) but not, by construction, complete or correct content. Our constrained-JSON condition reproduces this mechanism with open-weight models, and [[omissions and unsupported content persisted under it]]. We also note that open-weight 4B–8B models remain relevant where cost, latency, privacy, or on-premise deployment rule out commercial APIs. We do not evaluate proprietary models and state this as a limitation.

*Changes:* new discussion paragraph in Section [[6.4]]; limitations revised.

**3. Writing structure and clarity: connect ideas to methods and results.**

We revised the abstract, introduction, related work, and results so that each claim points to the section or table supporting it, and each results paragraph opens from a table and interprets it.

**4. Abstract: loosely connected sentences; the first and second sentences do not connect.**

The abstract is rewritten as a chain: the problem, why single scores cannot resolve it, our protocol, the archived findings, the format-control test, and the implication. Each sentence now follows from the previous one.

**5. Introduction: paragraph 1 duplicated in paragraph 2; contributions repeat the paragraphs above.**

We merged the first two paragraphs into one framing paragraph. The paragraph before the contributions now only states the setup, and each contribution bullet states what is new and where the evidence is, without repeating the text above it.

**6. Related work: unclear which parts concern JSON syntax versus semantics.**

We restructured the section as the reviewer suggested: first the work on syntactic validity, then work beyond syntax in three topics (schema conformance and design, content fidelity, evaluation metrics), and finally our position relative to both.

**7. Datasets: describe in tables rather than prose with numbers.**

Dataset statistics are now in an expanded Table [[1]] (source size, evaluated inputs, output specification, nesting depth, target length). The dataset subsections describe each task qualitatively.

**8. Results: numbers in tables; prose explains.**

All result numbers moved into tables. Among the changes, the paired prompting contrasts moved from the appendix into Section [[6.1]], and the correlation estimates and dataset-specific diagnostics have their own tables. The prose now interprets the tables without repeating their cells. As suggested, we also wrote a writing-rules skill for the LLM-assisted editing, which enforces this rule; it is included in the replication package.

**9. Length: 2/3 page short.**

The format-control experiment and the new tables bring the paper to the full eight pages.
