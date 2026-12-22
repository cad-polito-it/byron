---
name: banner
description: Check and write the license banner of a Byron file from the example files in this skill: the full banner with a HISTORY block in src/byron, the short banner in notebooks, and the text-only block for code in examples and test and for other files that support comments. Use it when creating a file in the Byron repo, when a file lacks a banner or has an outdated one, or when the user asks for a banner or HISTORY entry.
argument-hint: FILE
model: haiku
effort: low
---

# Banner

`$ARGUMENTS` is the file to check or update. If it is missing, use the file being created or edited in this conversation; ask only if there is none.

Check and update banners using the example files in this directory: `banner.py`, `banner.ipynb`, `banner.md`, `banner.txt`. They are separate examples: `banner.ipynb` says "This notebook is part of", `banner.md` and `banner.txt` say "This file is part of"; never merge them or copy the wording of one into another.

- Under `src/byron/`: use `banner.py`.
- Notebooks, wherever they are: the only cell of `banner.ipynb`, as the first cell (keep the notebook's own metadata).
- Code under `examples/` and `test/`: use `banner.txt`.
- Other files that support comments: use `banner.txt`.
- Markdown (`.md`) outside `.claude/` and `docs/`, `CLAUDE.md` included: use `banner.md`, as the first lines, or right after the YAML front matter if there is one. Exception: `README.md` and `CONTRIBUTING.md` get no banner.
- Markdown (`.md`) under `docs/`: no banner, whatever the file. The pages of the Jekyll site start with their front matter or their title.
- Anything under `.claude/`: no banner at all, whatever its type.
- JSON, `uv.lock`, `LICENSE`, `AUTHORS`: no banner.

Keep the example's text verbatim. Set the comment token to the file's language: `#` for Python, shell and similar; `//` for C, Go and similar; `/* ... */` for C-style block comments; `<!-- -->` for HTML; `rem` for `.cmd`. A shebang or `@echo off` stays on line 1, above the banner.

For `banner.py`, fill the HISTORY line as `CLAUDE.md` (Conventions, Banners) says: the `v1` date comes from the file's first commit (`git log --follow --diff-filter=A --format='%ad' --date=format:'%B %Y' -- FILE | tail -1`), a new file not yet committed takes the current month. `XY` is the author's two-letter tag (`GX`, `FA`, `DM`, `MS`), never an organization; a file written by Claude takes `Claude Code (CC)`, e.g. `# v1 / December 2026 / Claude Code (CC)`. Keep an existing HISTORY block as it is; a later entry goes below the last one, with the next version number (`# v1.1 / December 2026 / Claude Code (CC)`), and only when asked or for a substantial change.
