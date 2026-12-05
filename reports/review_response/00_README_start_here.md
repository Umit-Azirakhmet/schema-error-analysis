# Reviewer response: start here

This folder is the complete plan for answering the reviewer. Each document covers one kind of work. Do them in the order below. Every step says what to do, what you should see, and what to do if you see something else.

## What the reviewer asked for, and where it is handled

| Reviewer comment | What we do | Document |
| --- | --- | --- |
| "Not convinced the problem has to do with JSON specifically" | New experiment: same tasks with free JSON, schema-constrained JSON, and YAML. Plus an offline analysis of values lost while writing JSON. Reframe the paper around format-bound versus content failures. | 02, 03, 04 |
| "Practically solved in commercial models" | Discussion paragraph: commercial structured-output modes are constrained decoding; our constrained condition is the open-weight analogue and tests whether content failures survive it. | 04 |
| Writing structure: connect ideas to methods and results | Rewrite abstract, introduction, and contributions so each claim points to a section and a table. | 05 |
| Abstract sentences do not connect | New abstract with explicit transitions. | 05 |
| Intro paragraphs 1 and 2 duplicate; contributions repeat the intro | Merge paragraphs; rewrite contributions so they add information. | 05 |
| Related work mixes syntax and semantics | Restructure into "syntactic validity" then "beyond syntax" groups. | 05 |
| Datasets described in prose with numbers | Move the numbers into one dataset table. | 05 |
| Results numbers in prose | All numbers into tables; prose interprets. Writing-rules skill for the LLM writer. | 05, 06 |
| Paper is 2/3 page short | The new experiment section and tables fill the space. Page budget given. | 05 |
| (Response letter) | Point-by-point response draft. | 07 |

## The documents

| # | Document | What it involves | Where | Time |
| --- | --- | --- | --- | --- |
| 01 | `01_runpod_setup.md` | Rent a GPU, install software, smoke test | RunPod (browser) | 45 min |
| 02 | `02_rerun_format_control.md` | Run the new experiment on the GPU, download results | RunPod | 3 to 6 h, mostly waiting |
| 03 | `03_offline_analyses.md` | Score the new runs and the offline analysis on your laptop | Your PC | 20 min |
| 04 | `04_paper_reframing.md` | The scientific argument: why JSON, and commercial models | Writing | 2 h |
| 05 | `05_writing_revisions.md` | Section-by-section LaTeX edits and page budget | Writing | 4 to 6 h |
| 06 | `06_writing_rules_skill.md` | Install the "numbers in tables" rule for the LLM writer | Your PC | 5 min |
| 07 | `07_response_to_reviewers.md` | Point-by-point response letter | Writing | 1 h |

## Order of work

1. **Step 0 (5 minutes, required before the GPU):** push the new code to GitHub so the GPU machine can download it. See "Step 0" below.
2. Do **01**, then start **02**. While the GPU runs (hours), do **06**, then **04** and **05** with placeholders for the new numbers.
3. When **02** finishes, do **03**. It produces the tables. Fill the placeholders in **05** and **07**.

## Step 0: push the new code to GitHub

Open PowerShell in the repository folder (`schema-error-analysis`). Paste these lines one at a time.

```powershell
git status
```

You should see these new files listed (among others): `analysis/format_control.py`, `analysis/prose_vs_json.py`, `pipeline/scripts/run_review_experiments.py`, `pipeline/scripts/run_review_all.sh`, `pipeline/scripts/check_review_outputs.py`, `pipeline/prompts/prompting_review.md`, `pipeline/requirements-vllm.txt`, `tests/test_format_control.py`, `tests/test_review_runner.py`, `reports/review_response/`, `.cursor/skills/paper-writing-rules/SKILL.md`.

```powershell
git add .gitignore analysis/format_control.py analysis/prose_vs_json.py pipeline/scripts/run_review_experiments.py pipeline/scripts/run_review_all.sh pipeline/scripts/check_review_outputs.py pipeline/prompts/prompting_review.md pipeline/requirements-vllm.txt tests/test_format_control.py tests/test_review_runner.py reports/review_response .cursor/skills/paper-writing-rules
git commit -m "Add reviewer-response format-control experiment and plan"
git push origin codex/eacl-revision
```

You should see a line ending in `codex/eacl-revision -> codex/eacl-revision`. If `git push` asks you to log in, log in with your GitHub account.

## What is already done (no action needed)

- The new experiment code is written and tested (41 unit tests pass, including a full simulated GPU run).
- The `json_free` prompts were checked against all 4,192 archived prompts that were saved with the outputs: they are identical character for character. Qwen, Llama, and Mistral reproduce the archived free-JSON run. Gemma 3 4B does not; document 03 says to exclude that rerun from the format-control claims.
- The offline prose-versus-JSON analysis has already been run on the archived data. Results are in `results/prose_vs_json_summary.md`. Document 03 explains how to rerun it.

## Cost and time summary

| Item | Estimate |
| --- | --- |
| GPU | One A100 80GB or H100 80GB, on demand |
| GPU time | 3 to 6 hours including setup |
| Cost | About $5 to $20 at current RunPod prices (check the price shown when you deploy) |
| Disk | 150 GB pod volume (models are about 70 GB) |
