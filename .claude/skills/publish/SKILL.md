---
name: publish
description: Publish the current branch of the Byron repo. "publish to alpha" checks that the branch is committed and pushed (asking before doing it, if not), merges it into alpha, pushes alpha, and merges alpha back. "publish to pypi" ALSO publishes to alpha, and in addition runs the tests, bumps the version on alpha, builds the package and uploads it to PyPI. Use it when the user runs /publish, or asks to publish the current branch to alpha or to PyPI.
argument-hint: alpha | pypi
model: haiku
effort: low
---

# Publish

`$ARGUMENTS` is the target: `alpha` or `pypi`. If it is missing or is neither, ask which one; never assume PyPI.

Repo `~/Repos/byron`, remote `origin`. Run every git operation through the `github` skill, and follow its hard rules: let git sign (use `--no-gpg-sign` only after signing has failed), never credit Claude, never amend, force or rewrite history.

`alpha` is protected (changes should go through a pull request), but the user pushes to it directly: a push that GitHub reports as "Bypassed rule violations" has succeeded. Report the notice, and go on.

## Publish to alpha

1. Record the current branch as `BRANCH`. Stop if it is `alpha` or detached.
2. Check that the repo is committed and pushed: `git status --short` prints nothing, and `BRANCH` has an upstream and is not ahead of it. If not, list the pending changes and the unpushed commits, and **ask the user whether to commit and push them**: do neither without a yes. On yes, commit, staging files by name, and push `BRANCH`; leave out a change that looks unrelated or accidental (local kernel metadata in a notebook, a file the user is editing, build output), say so, and ask whether to publish without it. On no, stop: nothing is published.
3. Fetch, switch to `alpha`, and fast-forward it to `origin/alpha`. Stop if `alpha` and `origin/alpha` have diverged.
4. Merge `BRANCH` into `alpha`, and push `alpha`.
5. Switch back to `BRANCH`, and merge `alpha` into it. Do not push `BRANCH`.

On a merge conflict, abort the merge, switch back to `BRANCH`, and stop.

## Publish to PyPI

A publish to PyPI is **always a publish to alpha too**, without a separate request: it ends with `origin/alpha` holding the merge of `BRANCH` and the version bump that was uploaded, unless a step failed before the push.

An upload cannot be undone, and a version number cannot be uploaded twice: stop at the first failure.

1. Publish to alpha, steps 1 to 3 above, then merge `BRANCH` into `alpha` without pushing it. Stay on `alpha`.
2. Run `uv run pytest` (what CI runs) on the merged `alpha`. If anything fails, stop before pushing: report the failures, and that the local `alpha` holds an unpushed merge. Do not reset it. The one exception is the sandbox: if `test/runs/test_onemax.py::test_onemax` alone fails on `os.sysconf("SC_SEM_NSEMS_MAX")`, run the tests again outside the sandbox.
3. Bump the version: `uvx bumpver update`, never with `--allow-dirty`. `bumpver` refuses to run on a dirty tree, e.g. with changes left out in step 2 of "Publish to alpha": then stop, and report which files are dirty and why they were left out, so the user can commit, stash or discard them. `bumpver` commits the bump itself (`style(bumpver): Bump version to X`) and does not push: check that its commit touches only `pyproject.toml`, `docs/index.md` and `src/byron/global_symbols.py`.
4. Push `alpha`, with the merge and the bump.
5. Build: `rm -f dist/*.whl dist/*.tar.gz; uv build`. `dist/` must then hold exactly the wheel and the sdist of the new version.
6. Upload: `UV_PUBLISH_TOKEN=$(security find-generic-password -a "$USER" -s "pypi-token" -w) uv publish`. The token comes from the macOS keychain: never print it, log it or write it anywhere. Check the exit status, and that `https://pypi.org/pypi/byron/json` shows the new version.
7. Switch back to `BRANCH`, and merge `alpha` into it, so that it gets the bump. Do not push `BRANCH`.

If anything fails after the bump, report it and leave `alpha` as it is: do not revert, reset or force anything.

## Report

- `BRANCH`, and the changes left out of the commits, with the reason.
- The commits made, with hash, subject and signature status.
- Each merge (fast-forward, merge commit, or already up to date), with hashes.
- Each push output, verbatim, with any notice from GitHub.
- For PyPI: the test summary, the new version, the files in `dist/`, the `uv publish` output and exit status, and the version PyPI shows.
- Anything that failed: the command, its output verbatim, the step it stopped at, the likely cause, and what the user can do about it.
