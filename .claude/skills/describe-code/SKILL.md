---
name: describe-code
description: Describe Byron functions and classes in doc pages under docs/src, one page per function or class (source link, last-change commit, Overview, Pseudocode, annotated Implementation; a class has one Pseudocode and Implementation per method). Run it as /describe-code NAME for one function or class, or /describe-code --check to find the outdated and the missing pages and describe them.
argument-hint: NAME | PATH::NAME | --check
disable-model-invocation: true
model: sonnet
effort: medium
---

# Describe code

Run only when the user types `/describe-code`. Two modes, chosen by `$ARGUMENTS`:

- `NAME` or `PATH::NAME` (a function, a class, or `Class.method`, which means its class; `PATH` is the file, such as `src/byron/operators/frame_xovers.py::_swap_frame`): describe it, with steps 1 to 5 below. If the name is missing or ambiguous, list the candidates and stop.
- `--check`: find what needs a page, then describe each item with steps 1 to 5.

## Check mode

1. Run `uv run python .claude/skills/describe-code/check_docs.py` once, from the top of the repository. It does all the work in one pass: it marks the outdated pages (a page is outdated when the lines of its function or class changed, by `git blame -w`, after the page's last commit, or its mtime if it is uncommitted; uncommitted code counts as changed now) by inserting this warning under the title,

   ```text
   > **OUTDATED:** the code changed after this note was written. Run `/describe-code NAME` to update it.
   ```

   then lists the top-level functions and classes of `src/byron/` that have no page, and ends with `to describe:`, the list of items (`new` or `outdated`, `PATH::NAME`; a method asks for its whole class). It also lists the pages it cannot map to code (function deleted, or an operator generated at import time): report them, and do not delete or fix anything.
2. Report the counts and the list. With more than 10 items, ask which to do (all, a folder, the outdated only, the new only) before going on; otherwise go on.
3. Describe the items one at a time, in the order of the list, with steps 1 to 5 (the final test once, at the end). Do not stop at an item whose code looks wrong: report it and go on.

A page with the warning stays outdated until it is described again. Old per-method pages (`FILE/Class/method.md`) are still recognized; describing the class replaces them (step 2). Never commit.

## 1. Find the code and the facts

- Run `uv run python .claude/skills/describe-code/check_docs.py --info NAME`. It prints the source path relative to `src/byron/`, the line range, the commit that last changed those lines (short and full hash, time, subject), the time now, and, for a class, the line range of every method. Use these values as they are in the header: never type a hash, a time or a subject from memory. If it says some lines are uncommitted, write "(plus uncommitted changes)" at the end of the subject, inside the italics.
- Read only the function's or the class's own line range, with decorators. For the helpers it calls, read the signature and docstring only. For known bugs, `grep` the name in `extras/known-bugs.md`; do not read the file.
- Find the callers with one `grep -rn "NAME(" src/byron | head`. For a helper, note which genetic operators use it.
- Do not spawn subagents, and do not read files beyond those named here: `template.md` carries the house style. Read each source once; do not re-read what you have just written.

## 2. Place the page

One page per function and one per class, under `docs/src/`, mirroring `src/byron/`:

- The directories of `docs/src/` follow those of `src/byron/` exactly, and the last directory is the name of the source file, without `.py`: `src/byron/ea/operator_picker.py` → `docs/src/ea/operator_picker/`. A file always has its own directory, even when it holds a single function or class, and never shares one with another file. `__init__.py` is `__init__/`.

- A function or class `src/byron/MODULE/FILE.py::NAME` → `docs/src/MODULE/FILE/NAME.md`. For example, `src/byron/ea/checkpoint.py::save_checkpoint` → `docs/src/ea/checkpoint/save_checkpoint.md`, and `src/byron/ea/operator_picker.py::OperatorPicker` → `docs/src/ea/operator_picker/OperatorPicker.md`.
- The methods of a class are sections of the class page, never pages of their own. Nested functions are described in the step that defines them.
- A module at the top of the package, such as `src/byron/registry.py`, has its folder at the top of `docs/src/` (`docs/src/registry/`).
- A helper that nothing uses is deleted, with its page.

When describing a class, delete the old per-method folder `docs/src/MODULE/FILE/Class/` (its pages are superseded; read them first only if they hold facts the code does not show, such as measurements, and carry those over). If the page already exists, update it in place: keep its title, change only what the code shows is wrong or missing, and delete its `> **OUTDATED:**` warning and the blank line after it.

## 3. Structure of the page

Copy `template.md` (this skill's folder) to the page's path, replace the placeholders in angle brackets, and keep the parts in this order:

1. **Title**: `# NAME`, the bare function or class name. No banner: pages under `docs/` have none (see the `banner` skill).
2. **Kind**: only for the genetic operators, one line, ``Crossover (`num_parents=2`).``, `Mutation.` or `Initializer.`. Functions and classes have no kind line (their name tells).
3. **Header table**: `uv run python .claude/skills/describe-code/check_docs.py --header NAME` prints the title and the whole table, to be copied as it is. The first row is the icon (`| 🖌️ |  |`), whose cells are the header of the table. The rows are **Source**, a link to the file on GitHub whose text is the path relative to `src/byron/` (`ea/operator_picker.py`), in backticks, no leading slash; **Code time**, the time of the commit that last changed the code (`DD-Mon-YYYY HH:MM:SS`); **Commit**, one row with the short hash, as a link to the page of the commit on GitHub (`https://github.com/cad-polito-it/byron/commit/<full hash>`), followed by the subject of that commit in italics (``[`ff19574`](…) *style(src): annotate the code*``); and **Doc time**, when the page was written, now (`check_docs.py` reads it to tell when the code changed after the page). A page of a generated operator keeps the row values of its generator.
4. **`## Overview`**: one or two paragraphs. What it does, when it fails or aborts, which arguments it ignores; for a class, what it is for, who uses it, and the non-obvious design facts (measurements, constraints) that the code does not show. Say what it does, not how the code is written. For a helper, say which genetic operators use it ("Used by the genetic operators …").
5. **`## Pseudocode`** (functions): an optional one-line legend (e.g. "`fail` raises `ByronOperatorFailure`."), then a `text` block written from the actual source, not from the prose. Notation: `←` assignment, `∅`, `∈`, `∩`, `≠`. Every line ends with an aligned comment `# [n]` or `# [n, m]` naming the implementation steps it covers, optionally followed by a very short note such as `# [8] never last (L13)`. Known-bug IDs go in those notes.
5b. **`## Known bugs`** (only if there are any): between the Pseudocode and the Implementation, a bullet list of the known bugs and weird behaviors of this function, each with its ID from `extras/known-bugs.md` and its severity, e.g. "- **L20** (Low): `array_parameter(range(...))` ignores its length." and a clause on what it means here. In a class, a bug of one method goes in a `### Known bugs` between that method's Pseudocode and Implementation, and a bug of the class as a whole in a `## Known bugs` right after the Overview. A function without known bugs has no such section. Known-bug IDs in the pseudocode notes must be in the list.
6. **`## Implementation`** (functions): the source of the function, quoted in a `python` block, without its docstring (the Overview carries it). Add comments that start with `# [step n]` where step *n* begins, and are referenced by the pseudocode as `[n]`; any other comment explains a choice, a helper it calls or a known bug, and what the caller or wrapper does afterwards (for operators: the `@genetic_operator` wrapper, which drops invalid offspring and records lineage). Quote the code verbatim, except that a long run of similar lines (e.g., one `assert` per argument) may be cut to one example plus `# ...` and a comment naming the rest. Keep the comments short. The `# [step n]` marker stands alone on its line, or, if the code line leaves room (≤ 120 characters), at its end; it is never followed by other text on its own line. A `NOTE[CC]` comment, or any other comment, goes on the lines after the marker, e.g.

   ```python
   # [step 3]
   # NOTE[GX]: the keywords go to `alternative`, which takes those
   # starting with `_` as extra parameters and rejects the others (20-dec-2026)
   ```
7. **Classes**: after the Overview, one `## method` section per method in source order (`__init__` and the underscore methods included, the class's own `@property`, `@staticmethod` and `@classmethod` too, a property with its setter as one), each with its own `### Pseudocode` and `### Implementation`, built as in 5 and 6 (step numbers restart in each method). Every method opens with a description of one or two sentences (what it does, when it matters), right under its `##` heading. Be terse for the obvious ones: the description of an obvious magic method (`__str__`, `__repr__`, `__len__`, …) is simply "Magic method.", with no Pseudocode; for other trivial methods (properties, delegating wrappers) keep the two sentences short, and skip the Pseudocode if it only repeats the code in one line. Helper classes defined in the same file get their own pages, not sections.

Rules that apply to every page:

- Never hard-wrap: one paragraph or list item per line.
- Write the path of a repository file from the top of the repository (`src/byron/operators/frame_xovers.py`), except in the `Source` row, which is relative to `src/byron/`.
- Use formal American English and descriptive mood.
- Any `{{` or `{%` in the page goes inside `{% raw %}` … `{% endraw %}`, or the Jekyll build breaks.
- Known-bug IDs refer to `extras/known-bugs.md`.
- Links: in the prose (Overview, method descriptions, Known bugs; not in code blocks, headings or the header table), the first mention in each section, written in backticks, of a function or class that has a page in `docs/src/` is a relative link to that page (check every word in backticks: if it names the subject of a page, link it), e.g. ``[`simple_ea`](../simple_ea/simple_ea.md)``; `population.operators` or `Population.sort` link to the page of the class. A mention of a file of `docs/` (e.g. `docs/evolution.md`, `docs/operators.md`), in backticks or not, is a link to it too, relative to the page (``[`docs/evolution.md`](../../../evolution.md)``). A name that has pages in several folders (e.g. `as_forest`) is linked to the page of the same folder if there is one, else left plain; a page does not link to itself. When the page you write names something that has no page yet, no link; when you write a page, link the pages that already mention its name only if they are touched anyway.
- Bugs and weird behaviors: if, while describing, the code looks wrong (a bug, dead code, a misleading docstring, a surprising behavior) and `extras/known-bugs.md` does not list it, add it there (the next free ID of its severity, in the style of the neighbors, with file and line and a fix if obvious; never reuse an ID) and list it in the `Known bugs` section of the page. Do not fix the code.

## 4. Index and links

The list of pages in each top-level folder is generated (`{% include folder.html %}` lists every page below it), and so is the breadcrumb: do not add lines to the list. Only these cases need a change:

- A new top-level folder of `docs/src/` needs its `index.md`: the front matter `title: byron.<folder>`, the heading `` # `byron.<folder>` ``, one paragraph of one to three sentences that explains what the module is for (never hard-wrapped), and the include, as `test/test_docs_pages.py` expects. Deeper folders get no `index.md`.
- A new folder whose name starts with `_` goes in the `include` list of `docs/_config.yml`.
- A built-in genetic operator is also listed in `docs/operators.md`, with a link to its page: add or update its entry there.

## 5. Check and report

- Run `uv run pytest test/test_docs_pages.py -q`; it must pass (in `--check` mode, once after the last item).
- Each `[n]` in the pseudocode maps to a `# [step n]` in the implementation of the same function, and the page states no behavior the code lacks. Code that looks wrong is reported, not fixed.
- Report in two lines: the page path (created or updated, plus any other file changed or deleted and why), then the test counts and anything that looked wrong, with file, line and known-bug ID.

Do not commit.
