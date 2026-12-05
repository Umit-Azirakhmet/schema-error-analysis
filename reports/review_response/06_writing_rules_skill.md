# 06: The writing-rules skill for the LLM writer

Goal: whenever an AI assistant helps edit the paper, it automatically follows the reviewer's rules (numbers in tables, connected sentences, no duplication). The reviewer suggested exactly this: "Consider an .md skill for the LLM writer to enforce this rule."

## What was created

The skill file is `.cursor/skills/paper-writing-rules/SKILL.md` in this repository. It contains six rules and a checklist the assistant must run before returning text:

1. Numbers live in tables; prose interprets.
2. Every paragraph connects an idea to a method or a result.
3. Sentences connect, with explicit transitions.
4. No duplication (merged paragraphs; contributions add information).
5. Honest scope (gold-match proxies, exploratory associations, schema availability, format-control caveats, the failed Gemma vLLM replication, no unsupported claims about commercial models).
6. Plain, precise wording.

## Step 1: make sure Cursor sees it (Cursor users)

**1.1.** Open this repository folder in Cursor.

**1.2.** Check that the file exists:

```powershell
Get-Content .cursor/skills/paper-writing-rules/SKILL.md -TotalCount 4
```

You should see the first lines, starting with `---` and `name: paper-writing-rules`.

**1.3.** When asking the assistant to edit the paper, start the request with:

```
Use the paper-writing-rules skill. 
```

Cursor also loads it automatically when a request is about writing or editing the paper, because the skill's description says so.

## Step 2: using it with another assistant (ChatGPT, Claude.ai, Overleaf AI, etc.)

**2.1.** Open `.cursor/skills/paper-writing-rules/SKILL.md` and copy everything below the second `---` line.

**2.2.** Paste it at the start of your conversation, followed by:

```
Follow these rules for all text you write for this paper. Before returning any text, run the checklist and fix failures. Here is the section to revise:
```

**2.3.** Paste the LaTeX section after that.

## Step 3: check the result yourself (2 minutes per section)

After the assistant returns a section:

1. Search the returned text for digits (in most editors, regex search `[0-9]`). For each hit in results prose, ask: is this number in a table? If yes, delete it from the sentence. If no, move it into a table.
2. Read only the first sentence of each paragraph in order. They should tell the story of the section on their own.
3. Compare the contribution bullets with the paragraph above them. No sentence should say the same thing twice.
