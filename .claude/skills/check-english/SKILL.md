---
name: check-english
description: Check and correct the English (scope, clarity, and style after The Chicago Manual of Style, US English) of one file, of the docstrings and comments of a source file, or of a fragment of text; also of folders, using several subagents. Run it as /check-english FILE or TEXT.
argument-hint: FILE | TEXT | DIR ...
disable-model-invocation: true
model: sonnet
effort: medium
---

# Check English

`$ARGUMENTS` says what to check. If it is empty, check the text selected in the editor; if there is no selection, reply that the command needs a file or a text, `/check-english FILE`, and stop. Never pick anything else yourself.

The instructions for checking are in `${CLAUDE_SKILL_DIR}/checker.md`.

**Correct the files, then show a table of the main changes.** Never write a report file, and never commit.

## A fragment

A piece of text rather than a path, or the selection in the editor. **Start no subagent**: read `${CLAUDE_SKILL_DIR}/checker.md`, follow it yourself, and reply with the corrected text and the table. Read nothing else but those instructions and the style file they name. A selection that is part of a file is corrected in that file.

## One file

This is the usual case: `invocation.md`, or "the docstrings in cli.py". A bare file name is looked up with `git ls-files`; if several files match, ask which one. Do not read the file yourself.

Start one `general-purpose` agent, with `model: sonnet` and `effort: high`. Its prompt holds only:

- "Read `${CLAUDE_SKILL_DIR}/checker.md` and follow it.";
- the path of the file, from the top of the repository.

When it returns, give the user its table and open questions. Do not read the file or the diff to check them.

## Several files

For folders, globs, several files, or a description such as "all files in docs", do not check anything yourself: list the files, start the subagents, and sum up.

### 1. List the files

- A file named explicitly: take it as it is.
- A folder or a description: take its Markdown files, subfolders included unless the request says otherwise, with `git ls-files --cached --others --exclude-standard -- 'DIR/*.md'` (without subfolders: `':(glob)DIR/*.md'`). Source files are checked only if named, or if the request asks for them. Never take build output, such as `_site/`.
- A glob: expand it with the same command.

If nothing matches, say so and stop.

### 2. Split them into batches

- At most 20 files and about 100 KB per batch (`wc -c`). A larger single file is a batch of its own.
- Keep the files of a folder together. Split a folder that is too large; join small sibling folders.

If there are more than 10 batches, give the number of files and batches, ask the user whether to go on or to narrow the request, and stop until they answer.

### 3. Start the subagents

Start one `general-purpose` agent per batch, with `model: sonnet` and `effort: high`, at most 5 running at a time. Each prompt holds only:

- "Read `${CLAUDE_SKILL_DIR}/checker.md` and follow it.";
- the paths of the files in the batch, from the top of the repository.

Wait for all the agents. If one fails, start it once more, then report its files as not checked; it may have corrected some of them already.

### 4. Sum up

Join the agents' answers into one table of the main changes, at most about 20 rows, then the open questions. Add the number of files checked and changed, and any file not checked.
