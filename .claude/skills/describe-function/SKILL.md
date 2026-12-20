---
name: describe-function
description: Describe one Byron function or method in a doc page under docs/src, following the structure of the existing function notes (title, kind and location, Overview, Pseudocode with step references, Steps). Creates the note, or updates it if it exists, and checks the docs tree with test/test_docs_pages.py. Use it when the user runs /describe-function NAME or asks to document a function or method of Byron.
argument-hint: NAME or PATH::NAME
model: opus
effort: high
---

# Describe function

`$ARGUMENTS` names the function, or the method as `Class.method`, optionally prefixed by its file (`src/byron/operators/crossovers.py::bunch_onepoint_crossover`). If it is missing or ambiguous, list the candidates and stop.

## 1. Find the code

- Locate the definition in `src/byron/` (`grep -rnE "def NAME\b" src/byron`; for a method, `def method\b` inside `class Class`). One match is expected; with more than one and no file prefix, list them and stop.
- Read the whole function, its decorators, the helpers it calls, and the known bugs it touches in `extras/known-bugs.md`.
- Find its callers (`grep -rn "NAME(" src/byron`). For a helper, note which genetic operators use it.
- Read one existing note of the same kind, for the house style. Operators: `docs/src/operators/crossovers/bunch_onepoint_crossover.md`. Methods: `docs/src/classes/individual/Individual/clone.md`.

## 2. Place the note

The note goes under `docs/src/`, mirroring `src/byron/`:

- A function `src/byron/MODULE/FILE.py::NAME` → `docs/src/MODULE/FILE/NAME.md`. For example, `src/byron/ea/checkpoint.py::save_checkpoint` → `docs/src/ea/checkpoint/save_checkpoint.md`.
- A method `Class.method` of `src/byron/MODULE/FILE.py` → `docs/src/MODULE/FILE/Class/method.md`. For example, `Individual.clone` in `src/byron/classes/individual.py` → `docs/src/classes/individual/Individual/clone.md`. A property with its setter is one note.
- A module at the top of the package, such as `src/byron/registry.py`, has its folder at the top of `docs/src/` (`docs/src/registry/`).
- A helper that no genetic operator uses lives in `src/byron/operators/unused_tools.py`, and its note in `docs/src/operators/unused_tools/`.

If the note already exists, update it in place. Keep its title, and change only what the code shows is wrong or missing.

## 3. Structure of the note

Copy `template.md` (this skill's folder) to the note's path, replace the placeholders in angle brackets, and keep the parts in this order:

1. **Title**: `# NAME`, the bare function name, or `# Class.method`. No banner: pages under `docs/` have none (see the `banner` skill).
2. **Kind and location**: one line, the kind (for example ``Crossover (`num_parents=2`)``, `Mutation`, `Initializer`, `Function`, ``Method of `Individual` ``, ``Property of `Individual` ``), then `defined in` the path from the top of the repository, in backticks, without a leading slash.
3. **`## Overview`**: one paragraph. What the function does, when it fails or aborts, which arguments it ignores. Say what it does, not how the code is written. For a helper, say which genetic operators use it ("Used by the genetic operators …").
4. **`## Pseudocode`**: an optional one-line legend (e.g. "`fail` raises `ByronOperatorFailure`."), then a `text` block written from the actual source, not from the prose. Notation: `←` assignment, `∅`, `∈`, `∩`, `≠`. Every line ends with an aligned comment `# (n)` or `# (n, m)` naming the steps it implements, optionally followed by a very short note such as `# (8) never last (L13)`. Known-bug IDs go in those notes.
5. **`## Steps`**: numbered prose, one item per step, with what the pseudocode leaves out: the helpers it calls, the implementation choices, the known bugs, and what the caller or the wrapper does afterwards (for operators: the `@genetic_operator` wrapper, which drops invalid offspring and records lineage).

Rules that apply to every note:

- Never hard-wrap: one paragraph or list item per line.
- Write the path of a repository file from the top of the repository: `src/byron/operators/crossovers.py`.
- Use formal American English and descriptive mood.
- Any `{{` or `{%` in the page goes inside `{% raw %}` … `{% endraw %}`, or the Jekyll build breaks.
- Known-bug IDs refer to `extras/known-bugs.md`.

## 4. Index and links

The index of each top-level folder is generated (`{% include folder.html %}` lists every note below it), and so is the breadcrumb: do not add lines to any `index.md`. Only these cases need a change:

- A new top-level folder of `docs/src/` needs its `index.md`, with exactly the content `test/test_docs_pages.py` expects (front matter `title: byron.<folder>`, the heading `` # `byron.<folder>` ``, and the include). Deeper folders get no `index.md`.
- A new folder whose name starts with `_` goes in the `include` list of `docs/_config.yml`.
- A built-in genetic operator is also listed in `docs/operators.md`, with a link to its note: add or update its entry there.

## 5. Check

- `uv run pytest test/test_docs_pages.py`: the docs structure test. It must pass.
- The pseudocode matches the source: each step number in `# (n)` maps to a numbered step in `## Steps`.
- The note states no behavior the code does not have. If it finds code that looks wrong, it reports it, and does not fix it.

## 6. Report

Report in this order:

- The note path, and whether it was created or updated.
- Any other file changed (a new `index.md`, `docs/_config.yml`, `docs/operators.md`), and why.
- The docs test result (counts).
- Anything that looked wrong in the code, with file and line, and any known-bug ID.

Do not commit.
