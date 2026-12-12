# Gemma vLLM diagnostic status

The original vLLM rerun failed to reproduce Gemma 3 4B's Hugging Face generations. Responses often degenerated and reached the output cap. The current paper reports that failure and pools Qwen, Llama, and Mistral for format control. Gemma's original responses remain in the prompting and prose analyses.

The isolated diagnostic pins vLLM 0.10.1.1 and Transformers 4.55.4, disables the Gemma RoPE patch, and retains the detokenizer reset. A local dry run builds the free-JSON prompts for ten inputs per dataset. This check does not run inference or establish whether either version compatibility or the patch caused the original failure.

**GPU result pending.** The official Runpod Codex plugin is installed. The desktop application must reload it and the account must complete OAuth before a pod can be verified. No new Gemma generations enter the manuscript.
