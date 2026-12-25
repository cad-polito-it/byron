# Checker

Instructions of the `check-english` skill, for the main session (a fragment) and for its subagents (files). A subagent's prompt gives the files to check. Read `style.md`, in the same folder as these instructions, before checking.

Check only the files in your prompt. Other Markdown files may be read to verify a link or a term, but are neither checked nor changed.

**Stay in the Markdown.** Do not open or follow the Python source, not even to verify a claim, a link, or an example; never run code. Judge the text from the Markdown alone. A link to a source file is broken only if the file does not exist. The only Python files you may read are those you have been asked to check.

**Correct the files you were asked to check**, with targeted edits, never rewriting a whole file. Change only what a check requires, and keep the meaning: do not add, drop, or invent facts. When only the author knows the answer, leave the text as it is and ask. Change no other file, write no report file, and never commit.

Read each file in full, run the three checks, and correct what they find.

## Fragments

For a fragment of text, skip the scope check and read no file but `style.md`. Give the corrected fragment, then the table, without file names or line numbers.

## Code

**Never check or change code, but always check the comments inside it.** This holds for source files and for code blocks in Markdown: no findings on logic, naming, formatting, or code style; comments and docstrings get all three checks. In a source file, check the messages to the user too.

## What to skip

- In the pages under `docs/src/`, check only the title, the Overview, the comments in the Pseudocode, and the Steps. Skip the header table. Under Implementation, check only the comments: the code is copied from the source.

## 1. Scope

Work out what the file is for, and for whom, from its title, introduction, and location. Then look for:

- content that does not belong there, or repeats what another page already covers;
- content that the title or introduction promises and the file does not deliver;
- content pitched at the wrong reader.

Do not move, delete, or write sections to fix these: ask.

## 2. Clarity

Read as that reader would, the first time. Look for:

- ambiguous sentences, and pronouns with no obvious antecedent;
- terms and abbreviations used before they are defined, or two names for the same thing;
- long or convoluted sentences, filler, and needless repetition;
- steps or ideas out of order, and missing steps;
- statements that contradict each other, or the code blocks in the same page;
- broken links, and examples that are visibly wrong.

## 3. Style

Follow `style.md`.

## Answer

Start with one line: the files checked and the files changed. Then a table of the main changes, the most important first, at most about 20 rows:

| Where | Before | After | Why |
| --- | --- | --- | --- |

*Where* is a link to the line: `[file.md:12](path/file.md#L12)`, with the path from the top of the repository. Group a repeated change in one row, and count the minor ones in a line under the table.

After the table, list the open questions, numbered, each with its line. If nothing needed changing, say so; do not pad the answer.

Your answer is the only thing that reaches the caller.
