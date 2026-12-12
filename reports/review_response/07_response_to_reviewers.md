# Response to the reviewer

Thank you for the review. We revised both the scientific framing and the presentation, and added checks that explain several of the largest effects.

## 1. Which failures are specific to JSON?

We distinguish syntax-only constraints from schema constraints. On ARQA and SchemaToJSON, syntax constraints improve parsing while producing little change in omission, unsupported paths, or wrong values among answers that parse under both conditions. On DeepJSONEval, schema constraints also reduce structural omissions and unsupported paths, while wrong values rise slightly. This is why we report both conformance and content measures.

DeepJSONEval YAML responses often add an outer key, usually the schema title. Scoring the inner mapping removes almost all of the apparent increases in omissions and unsupported paths. In the original DeepJSONEval two-part responses, values found literally in prose can still be wrong, misplaced, or missing in the same response's JSON.

These changes appear in Sections 1, 5.4, 5.5, and 6.4 and Tables 7, 8, and 17.

## 2. Relation to commercial structured-output modes

Section 6.5 discusses how supported schemas constrain completed outputs in some commercial APIs. Our open-weight experiments show why content checks remain necessary after structural conformance improves. Open-weight models also support local processing of private data, direct control of decoding, and replication with the same checkpoints. We did not test proprietary models.

## 3. Explain major effects

Section 6.1 and Table 4 show that a single closing brace repairs the Qwen syntax failures and most of the Llama failures we observe under few-shot prompting. For Gemma, a majority of the few-shot outputs contain an assigned demonstration's answer prefix, and all such outputs fail the current schema. Delimiter repair establishes parseability. It does not establish value fidelity.

## 4. Abstract

The abstract now introduces the three prompting strategies before their results and distinguishes syntax-only constraints from schema constraints.

## 5. Introduction and contributions

The opening asks which failures persist when the output format is constrained or changed. Each contribution points to the method or result that supports it.

## 6. Related work

Section 2 groups prior work by syntactic validity, schema conformance, and content fidelity. It includes JSONSchemaBench and StructEval and explains how our matched-input comparisons complement them.

## 7. Datasets

Table 1 reports source splits or raw sizes, evaluated counts, output specifications, and target lengths. Section 4 describes the tasks and how their evaluation subsets were selected.

## 8. Results tables

The tables carry point estimates, denominators, and intervals. The results prose explains the diagnostic patterns. The paired prompting contrasts and mechanism diagnostics are in the main text, alongside the new format-control and prose–JSON results.

## 9. Length

The review PDF keeps the main text and main results tables within the eight-page allowance.

## Additional changes

We restored benchmark citations and added references for the models and vLLM. Section 5.2 and Limitations disclose that resetting the seed for each input produces few distinct demonstration sets. Table 12 documents Gemma's failed vLLM replication. A separate check with an earlier Transformers version and the RoPE patch disabled also failed to reproduce the original generations. Gemma remains in the original-run analyses and is excluded from the format-control comparison. Section 5.3 and Table 9 identify independent language-model agents and agent adjudication as the source of the development labels.
