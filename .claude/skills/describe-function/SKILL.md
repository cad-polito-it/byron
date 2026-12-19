---
name: describe-function
description: Describe one Byron function or method in a doc page under docs/src, following the structure of the existing function notes (title, kind and location, Overview, Pseudocode with step references, Steps). Creates the note, or updates it if it exists, and lists it in the index of its top-level folder. Use it when the user runs /describe-function NAME or asks to document a function or method of Byron.
argument-hint: NAME or PATH::NAME
model: opus
effort: high
---

# Describe function

`$ARGUMENTS` names the function, or the method as `Class.method`, optionally prefixed by its file (`src/byron/operators/crossovers.py::bunch_onepoint_crossover`). If it is missing or ambiguous, list the candidates and stop.

## 1. Find the code

- Locate the definition in `src/byron/` (`grep -rn "def NAME\b" src/byron`). One match is expected; more than one needs the file prefix.
- Read the whole function, its decorators, the helpers it calls, and the known bugs it touches in `extras/known-bugs.md`.
- Read one existing note of the same kind, for the house style. Operators: `docs/src/operators/crossovers/bunch_onepoint_crossover.md`. Methods: `docs/src/classes/individual/Individual/clone.md`.

## 2. Place the note

The note goes under `docs/src/`, mirroring `src/byron/`:

- A function `src/byron/MODULE/FILE.py::NAME` → `docs/src/MODULE/FILE/NAME.md`. For example, `src/byron/ea/checkpoint.py::save_checkpoint` → `docs/src/ea/checkpoint/save_checkpoint.md`.
- A method `Class.method` of a class in `src/byron/classes/individual.py` → `docs/src/classes/individual/Individual/method.md`. A property with its setter is one note.
- Module-level folders stay as they are: `docs/src/operators/` for operators, `docs/src/tools/` and so on for the rest.

If the note already exists, update it in place. Keep its title, and change only what the code shows is wrong or missing.

## 3. Structure of the note

Copy `template.md` (this skill's folder) to the note's path, replace the placeholders in angle brackets, and keep the parts in this order:

1. **Banner**: the short banner from the `banner` skill (`banner.md`), as the first lines. It is required by the rule for Markdown files.
2. **Title**: `# NAME`, the bare function name, or `# Class.method`.
3. **Kind and location**: one line, the kind (for example `Crossover (num_parents=2)`, `Mutation`, `Initializer`, `Function`, `Method of Individual`), then `defined in` the path from the top of the repository, in backticks, without a leading slash. Add the extra facts that matter (`num_parents=2`).
4. **`## Overview`**: one paragraph. What the function does, when it fails or aborts, which arguments it ignores. Say what it does, not how the code is written.
5. **`## Pseudocode`**: an optional one-line legend (e.g. "`fail` raises `ByronOperatorFailure`."), then a `text` block written from the actual source, not from the prose. Notation: `←` assignment, `∅`, `∈`, `∩`, `≠`. Every line ends with an aligned comment `# (n)` or `# (n, m)` naming the steps it implements, optionally followed by a very short note such as `# (8) never last (L13)`. Known-bug IDs go in those notes.
6. **`## Steps`**: numbered prose, one item per step, with what the pseudocode leaves out: the helpers it calls, the implementation choices, the known bugs, and what the caller or the wrapper does afterwards (for operators: the `@genetic_operator` wrapper, which drops invalid offspring and records lineage).

Rules that apply to every note:

- Never hard-wrap: one paragraph or list item per line.
- Write the path of a repository file from the top of the repository: `src/byron/operators/crossovers.py`.
- Use formal American English and descriptive mood.
- Any `{{` or `{%` in the page goes inside `{% raw %}` … `{% endraw %}`, or the Jekyll build breaks.
- Known-bug IDs refer to `extras/known-bugs.md`.

## 4. Index

Each top-level folder of `docs/src/` has an `index.md` that lists every note below it, by module and class. After creating a note, add a line for it under the right module or class, in the same style as the existing lines. Keep the list alphabetical as the index already does. The breadcrumb include is automatic.

## 5. Check

- `uv run pytest test/test_docs_pages.py`: the docs structure test. It must pass for the new note and index.
- The pseudocode matches the source: each step number in `# (n)` maps to a numbered step in `## Steps`.
- The note states no behavior the code does not have. If it finds code that looks wrong, it reports it, and does not fix it.

## 6. Report

Report in this order:

- The note path, and whether it was created or updated.
- The index file changed, and the line added.
- The docs test result (counts).
- Anything that looked wrong in the code, with file and line, and any known-bug ID.

Do not commit.
