---
name: publish
description: Publish the current branch of the Byron repo. "publish to alpha" commits and pushes pending changes, merges the branch into alpha, pushes alpha, and merges alpha back into the branch. "publish to pypi" does the same, then bumps the version, builds the package and uploads it to PyPI. Use it when the user runs /publish, or asks to publish the current branch to alpha or to PyPI.
model: haiku
effort: low
---

# Publish

Run every git operation below through the `github` skill. Repo `~/Repos/byron`, remote `origin`.

## Publish to alpha

1. Note the current branch. Stop if it is `alpha` or detached.
2. If the tree has changes, commit them and push the branch.
3. Fetch, switch to `alpha`, and fast-forward it to `origin/alpha`. Stop if it is not a fast-forward.
4. Merge the branch into `alpha`, and push `alpha`.
5. Switch back to the branch and merge `alpha` into it. Do not push the branch.

On a merge conflict, abort the merge, switch back to the branch, and stop.

## Publish to PyPI

1. Publish to alpha, as above.
2. Switch to `alpha`.
3. Bump the version: `uvx bumpver update`. It commits the bump on `alpha`.
4. Build: `rm dist/*; uv build`.
5. Upload: `UV_PUBLISH_TOKEN=$(security find-generic-password -a "$USER" -s "pypi-token" -w) uv publish`. The token is read from the macOS keychain; never print it or write it anywhere.
6. Switch back to the original branch and merge `alpha` into it, so that it gets the version bump. Do not push the branch.

Stop at the first failing step. If the upload fails after the bump, report it and leave `alpha` as it is: do not revert or force anything.

## Report

- The merge into `alpha` and the merge back: fast-forward, merge commit, or already up to date, with hashes.
- For PyPI: the new version, the built files in `dist/`, and the upload output verbatim.
- The commits made, and whether each is signed.
- The push output, verbatim, including any branch-protection notice from GitHub.
- Anything that failed, verbatim.
