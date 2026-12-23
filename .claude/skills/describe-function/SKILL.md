---
name: describe-function
description: Describe one Byron function or method in a doc page under docs/src, following the structure of the existing function notes (title, kind and location, Overview, Pseudocode with step references, Steps). Creates the note, or updates it if it exists, and checks the docs tree with test/test_docs_pages.py. Use it when the user runs /describe-function NAME, --check or --all, or asks to document a function or method of Byron, or to check whether the docs are outdated.
argument-hint: NAME or PATH::NAME, --check [NAME ...], or --all
model: sonnet
effort: high
---

# Describe function

Three modes, chosen by `$ARGUMENTS`:

- `NAME` or `PATH::NAME`: describe one function (steps 1 to 5 below).
- `--check [NAME ...]`: check the notes (all of them, or the named ones), mark the outdated ones, and stop. Describe nothing.
- `--all`: run the check, then describe every outdated note, one at a time, with steps 1 to 5. Report the list first and the results at the end.

## Check mode

Run `uv run python .claude/skills/describe-function/check_docs.py [--dry-run] [NAME ...]` from the top of the repository. A note is outdated when the lines of its function changed (`git blame -w`; uncommitted lines count as changed now) after the note's last commit (or its mtime, if it has uncommitted changes). The script inserts this warning right under the note's title and never touches anything else:

```text
> **OUTDATED:** the code changed after this note was written. Run `/describe-function NAME` to update it.
```

A note that already has the warning stays outdated until it is described again. The script also lists the notes it cannot map to a function (function deleted, or an operator generated at import time): report them, and do not delete or fix anything. When the user has just modified a function and asked only to flag its note, run it with that name and do not describe it. Notes and warning lines are never committed by this skill.

`$ARGUMENTS` names the function, or the method as `Class.method`, optionally prefixed by its file (`src/byron/operators/frame_xovers.py::_swap_frame`). If it is missing or ambiguous, list the candidates and stop.

## 1. Find the code

- Locate the definition in `src/byron/` (`grep -rnE "def NAME\b" src/byron`; for a method, `def method\b` inside `class Class`). One match is expected; with more than one and no file prefix, list them and stop.
- Read only the function's own line range, with its decorators. For the helpers it calls, read the signature and docstring only. For known bugs, `grep` the function name in `extras/known-bugs.md`; do not read the file.
- Find its callers with one `grep -rn "NAME(" src/byron | head`. For a helper, note which genetic operators use it.
- Do not spawn subagents, and do not read files beyond those named here: `template.md` carries the house style.

## 2. Place the note

The note goes under `docs/src/`, mirroring `src/byron/`:

- A function `src/byron/MODULE/FILE.py::NAME` → `docs/src/MODULE/FILE/NAME.md`. For example, `src/byron/ea/checkpoint.py::save_checkpoint` → `docs/src/ea/checkpoint/save_checkpoint.md`.
- A method `Class.method` of `src/byron/MODULE/FILE.py` → `docs/src/MODULE/FILE/Class/method.md`. For example, `Individual.clone` in `src/byron/classes/individual.py` → `docs/src/classes/individual/Individual/clone.md`. A property with its setter is one note.
- A module at the top of the package, such as `src/byron/registry.py`, has its folder at the top of `docs/src/` (`docs/src/registry/`).
- A helper that nothing uses is deleted, with its note.

If the note already exists, update it in place. Keep its title, and change only what the code shows is wrong or missing. Delete its `> **OUTDATED:**` warning line, and the blank line after it, once the note matches the code.

## 3. Structure of the note

Copy `template.md` (this skill's folder) to the note's path, replace the placeholders in angle brackets, and keep the parts in this order:

1. **Title**: `# NAME`, the bare function name, or `# Class.method`. No banner: pages under `docs/` have none (see the `banner` skill).
2. **Kind and location**: one line, the kind (for example ``Crossover (`num_parents=2`)``, `Mutation`, `Initializer`, `Function`, ``Method of `Individual` ``, ``Property of `Individual` ``), then `defined in` the path from the top of the repository, in backticks, without a leading slash.
3. **`## Overview`**: one paragraph. What the function does, when it fails or aborts, which arguments it ignores. Say what it does, not how the code is written. For a helper, say which genetic operators use it ("Used by the genetic operators …").
4. **`## Pseudocode`**: an optional one-line legend (e.g. "`fail` raises `ByronOperatorFailure`."), then a `text` block written from the actual source, not from the prose. Notation: `←` assignment, `∅`, `∈`, `∩`, `≠`. Every line ends with an aligned comment `# (n)` or `# (n, m)` naming the steps it implements, optionally followed by a very short note such as `# (8) never last (L13)`. Known-bug IDs go in those notes.
5. **`## Steps`**: numbered prose, one item per step, with what the pseudocode leaves out: the helpers it calls, the implementation choices, the known bugs, and what the caller or the wrapper does afterwards (for operators: the `@genetic_operator` wrapper, which drops invalid offspring and records lineage).

Rules that apply to every note:

- Never hard-wrap: one paragraph or list item per line.
- Write the path of a repository file from the top of the repository: `src/byron/operators/frame_xovers.py`.
- Use formal American English and descriptive mood.
- Any `{{` or `{%` in the page goes inside `{% raw %}` … `{% endraw %}`, or the Jekyll build breaks.
- Known-bug IDs refer to `extras/known-bugs.md`.

## 4. Index and links

The index of each top-level folder is generated (`{% include folder.html %}` lists every note below it), and so is the breadcrumb: do not add lines to any `index.md`. Only these cases need a change:

- A new top-level folder of `docs/src/` needs its `index.md`, with exactly the content `test/test_docs_pages.py` expects (front matter `title: byron.<folder>`, the heading `` # `byron.<folder>` ``, and the include). Deeper folders get no `index.md`.
- A new folder whose name starts with `_` goes in the `include` list of `docs/_config.yml`.
- A built-in genetic operator is also listed in `docs/operators.md`, with a link to its note: add or update its entry there.

## 5. Check and report

- Run `uv run pytest test/test_docs_pages.py -q`; it must pass.
- Each step number in `# (n)` maps to a numbered step in `## Steps`, and the note states no behavior the code lacks. Code that looks wrong is reported, not fixed.
- Report in two lines: the note path (created or updated, plus any other file changed and why), then the test counts and anything that looked wrong, with file, line and known-bug ID.

Do not commit.
