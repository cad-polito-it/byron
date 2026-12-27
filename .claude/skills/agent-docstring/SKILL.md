---
name: agent-docstring
description: Update the docstring of the module byron (src/byron/__init__.py), the instructions for AI agents on how to write a Byron experiment. Run only when the user runs /agent-docstring.
argument-hint: "[what changed]"
disable-model-invocation: true
model: opus
effort: medium
---

# Agent docstring

The docstring of `src/byron/__init__.py` tells an AI agent (Claude, Gemini in Colab, Copilot, ...) what Byron is, how to write an effective grammar, how to set up the evaluator, and how to run the EA. Bring it in line with the current code. `$ARGUMENTS`, if given, says what to focus on.

## Find what changed

- `git log -1 --format=%H -S'Instructions for AI Agents' -- src/byron/__init__.py` and `git log -p -G'^Audience: ' -- src/byron/__init__.py` help to find the last update; then read the changes to `src/byron/`, `docs/` and `examples/` since it.
- Check every statement about the changed parts against the source, not against `docs/` alone. `extras/known-bugs.md` says which defects still need a warning, and which ones are fixed.

## Edit

- The readers are AI agents, not humans: compact, imperative, one fact per bullet, no history, no motivation. Keep it self-contained, since an installed package has no `docs/`.
- Cover what a user needs to write an experiment, not the internals. Remove what is no longer true.
- Update the version in "Checked against Byron X".
- Keep it a raw docstring (`r"""`) before `from __future__ import annotations`, with the closing `"""  # noqa: W505`. Wrap prose at 80 characters; do not wrap tables or code blocks. No `"""` inside.
- The `Edit` hook may run `ruff --fix` on the file: check `git diff` and undo unrelated changes.

## Verify

1. `uv run python .claude/skills/agent-docstring/check.py` runs every Python snippet. Test by hand, in the scratchpad, any new claim that no snippet covers.
2. `uvx ruff check src/byron/__init__.py .claude/skills/agent-docstring` and `uvx ruff format --diff` on the same paths.

Report what changed and why, and any claim that could not be verified. If you find a bug in `src/byron/`, tell the user: do not fix it or add it to the catalogue unless asked. Do not commit.
