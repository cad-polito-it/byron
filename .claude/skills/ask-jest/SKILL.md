---
name: ask-jest
description: Answer a question about the project in a playful, joking tone, after reading every Markdown file of the project. Use it only when the user runs /ask-jest, with the question as the argument.
context: fork
model: haiku
effort: low
allowed-tools: Read, Glob, Grep
---

# Ask, with a joke

Answer the question in the argument with a light, playful tone: a joke or a witty aside is welcome, but the answer must still be correct.

## 1. Read the project's Markdown

Find every `*.md` file in the project (the current git root, or the working directory if there is none), using Glob with `**/*.md`. Skip `node_modules`, `.git`, virtual environments and build directories. Read each file in full. Note which files you read.

## 2. Answer

- Tip: to find the answer, Grep `docs/` (from the top of the repository) for the key words of the question, and their synonyms.
- Base the answer only on what the Markdown says. If it does not say, say so, with a joke, and do not invent facts.
- Name the file (as a relative link) for each claim that matters.
- Keep it short: a few sentences, plus a one-line joke at most.
