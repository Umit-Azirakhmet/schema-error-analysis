# 02: Run the format-control experiment on the GPU

Goal: 36 finished runs (3 datasets × 4 models × 3 output conditions, 15,576 generations), downloaded to your PC.

Before you start: `01_runpod_setup.md` finished with `36 of 36 runs complete.` in the smoke test.

## What this experiment is (read once)

The reviewer doubts that the failures are specific to JSON. We rerun the zero-shot condition on all 1,298 inputs with four models under three output conditions:

| Condition | Prompt | Decoding | What it isolates |
| --- | --- | --- | --- |
| `json_free` | The archived zero-shot JSON prompt, unchanged | Free (greedy) | Replication of the archived run with a new inference engine |
| `json_constrained` | Same prompt | Constrained: DeepJSONEval to each row's JSON Schema; ARQA and SchemaToJSON (no formal schema) to any valid JSON object | What remains when syntax (and, for DeepJSONEval, schema) is guaranteed. This is what commercial "structured output" modes do. |
| `yaml` | Same task, same fields, answer requested as YAML | Free (greedy) | Whether failures move when the serialization format changes |

Failures that disappear under `json_constrained` or change under `yaml` are bound to the format. Failures that persist in all three are content failures that occur regardless of format. Either outcome answers the reviewer.

All settings match the archived run: greedy decoding, at most 4,096 new tokens, the same chat templates, Qwen thinking disabled, float16 (bfloat16 for Gemma), and the same tokenization path.

## Step 1: open a terminal that survives disconnects

The full run takes hours. If you close the browser, a normal terminal dies with it. `tmux` keeps it alive.

**1.1.** In the JupyterLab terminal on the pod:

```bash
which tmux || (apt-get update && apt-get install -y tmux)
```

You should see a path like `/usr/bin/tmux` (possibly after some install text).

**1.2.** Start a tmux session named `review`:

```bash
tmux new -s review
```

You should see the terminal clear and a green bar appear at the bottom. You are now inside tmux.

**1.3.** Load the settings (required in every new terminal):

```bash
source /workspace/env.sh
```

## Step 2: start the full run

**2.1.** Paste:

```bash
bash pipeline/scripts/run_review_all.sh
```

You should see `=== google/gemma-3-4b-it ===`, model loading messages, and then progress lines like:

```
[ARQA | json_free] 0 done, 535 to go -> /workspace/schema-error-analysis/pipeline/outputs_review/arqa_gemma-3-4b-it_json_free
  64/535 rows written
  128/535 rows written
```

The four models run one after another: Gemma, Llama, Qwen, Mistral.

**2.2.** Leave tmux without stopping the run: press **Ctrl+B**, release both keys, then press **D**.

You should see `[detached (from session review)]`. The run continues in the background. You may now close the browser tab or your laptop.

## Step 3: check progress (any time)

**3.1.** Open the pod's JupyterLab again (RunPod > Pods > Connect > Jupyter Lab), open a terminal, then:

```bash
source /workspace/env.sh
python pipeline/scripts/check_review_outputs.py
```

You should see a 36-row table. Rows turn from `MISSING` to `INCOMPLETE` to `OK` as the run proceeds. The `cut_off` column counts answers that hit the 4,096-token cap. Some cut-offs on SchemaToJSON are expected (the archived run had 452 over all methods).

**3.2.** To watch the live output, reattach to tmux:

```bash
tmux attach -t review
```

Detach again with **Ctrl+B** then **D**. Do **not** press Ctrl+C inside tmux: that stops the run.

**3.3.** Rough timing on an A100 80GB: Gemma 20 to 40 minutes; each 7B to 8B model 40 to 90 minutes. Constrained decoding is the slowest condition. If a run seems stuck, check the GPU is busy with `nvidia-smi` (the `GPU-Util` column should be high).

## Step 4: if anything stops (crash, pod restart, you pressed Ctrl+C)

Nothing is lost. Every 64 rows are saved to disk as they finish. Reattach or open a new terminal, then:

```bash
tmux new -s review   # or: tmux attach -t review
source /workspace/env.sh
bash pipeline/scripts/run_review_all.sh
```

Finished rows are skipped; you should see lines like `[ARQA | json_free] 535 done, 0 to go`.

> If the pod was **Stopped** (not Terminated) and you start it again, everything in `/workspace` is still there. If you see `ModuleNotFoundError` after a restart, run `source /workspace/env.sh` again.
>
> If one model keeps failing (for example a download error), you can run models one at a time:
> `python pipeline/scripts/run_review_experiments.py --model mistralai/Mistral-7B-Instruct-v0.3`
> (the other names are `google/gemma-3-4b-it`, `meta-llama/Llama-3.1-8B-Instruct`, `Qwen/Qwen3-8B`).

## Step 5: confirm it finished

**5.1.**

```bash
python pipeline/scripts/check_review_outputs.py
```

You should see every row `OK`, then:

```
36 of 36 runs complete.
EVERYTHING IS DONE. Go to the "Download the results" step.
```

> If some rows show a non-zero `errors` column, run `bash pipeline/scripts/run_review_all.sh` once more (failed rows are retried). If errors persist, they are recorded in the files with the error message and the analysis treats them as missing generations; note the count for the paper.

## Step 6: download the results

**6.1.** Pack everything into one file:

```bash
cd /workspace/schema-error-analysis
tar -czf /workspace/review_outputs.tgz pipeline/outputs_review logs
ls -lh /workspace/review_outputs.tgz
```

You should see a file of roughly 50 to 200 MB.

**6.2.** In JupyterLab's file browser (left panel), click the folder icon, navigate up to `/workspace` (click the folder name at the top of the panel until you see `review_outputs.tgz`). **Right-click** `review_outputs.tgz` **> Download.** Save it on your PC.

> If the browser download fails (large file): on the pod run `runpodctl send /workspace/review_outputs.tgz` (runpodctl comes preinstalled on RunPod pods). It prints a code like `runpodctl receive 1234-abcd-...`. Install runpodctl on your PC (https://github.com/runpod/runpodctl/releases, Windows .exe) and run that receive command in PowerShell.

**6.3.** On your PC, move `review_outputs.tgz` into the repository folder (`schema-error-analysis`). In PowerShell, inside that folder:

```powershell
tar -xzf review_outputs.tgz
python pipeline/scripts/check_review_outputs.py
```

On a Mac, `python` is not installed. Use `python3 pipeline/scripts/check_review_outputs.py` instead.

You should see the same `36 of 36 runs complete.` on your PC.

## Step 7: stop paying

**Only after step 6.3 succeeded on your PC:** in RunPod > Pods, click your pod, **Stop**, then **Terminate** (the trash icon). Terminating deletes the pod's disk, which is why you check the download first.

You should see the pod disappear from the list, and the hourly charge stop under Billing.

## Step 8: save the outputs in the repository

The archived generations are committed to the repository, so commit these too. Run this on your PC, in the repository folder, after step 6.3. This commit is the results only.

```powershell
git add pipeline/outputs_review
git commit -m "Add reviewer-response format-control generations"
git push origin codex/eacl-revision
```

## Step 9: save the run fixes in the repository

Step 8 does not include the code. The two vLLM edits on the pod were made inside the virtualenv (`vllm/v1/engine/detokenizer.py` and `vllm/transformers_utils/config.py`). Those files are not part of this repository, and `git add` will not see them. The same behavior is in the scripts below, which is what a later reader opens.

Do this on your PC after step 8, still in the repository folder. Do not copy files out of the pod's virtualenv.

```powershell
git add pipeline/scripts/run_review_experiments.py pipeline/scripts/check_review_outputs.py pipeline/requirements-vllm.txt reports/review_response/04_paper_reframing.md reports/review_response/05_writing_revisions.md reports/review_response/02_rerun_format_control.md
git commit -m "Record the vLLM fixes used for the format-control runs"
git push origin codex/eacl-revision
```

`run_review_experiments.py` holds both engine fixes: the Gemma RoPE flatten, and the decode-stream reset. `check_review_outputs.py` reads each output line on newline only, so a Unicode line separator inside a response does not break the progress table. `requirements-vllm.txt` pins Transformers 4.57.3. Documents 03, 04, and 05 now say how to write this run: Gemma's vLLM outputs did not reproduce the archive, so format-control claims use the other three models. Do not describe the decode-stream reset as leaving the Gemma rerun comparable to the archive.

Next: `03_offline_analyses.md`.
