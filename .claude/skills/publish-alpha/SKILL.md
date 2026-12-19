---
name: publish-alpha
description: Publish the current branch of the Byron repo to alpha: commit and push pending changes, merge the branch into alpha, push alpha, then merge alpha back into the branch. Use it when the user runs /publish-alpha or asks to publish the current branch to alpha.
model: haiku
effort: low
---

# Publish alpha

Run every git operation below through the `github` skill. Repo `~/Repos/byron`, remote `origin`.

## Steps

1. Note the current branch. Stop if it is `alpha` or detached.
2. If the tree has changes, commit them and push the branch.
3. Fetch, switch to `alpha`, and fast-forward it to `origin/alpha`. Stop if it is not a fast-forward.
4. Merge the branch into `alpha`, and push `alpha`.
5. Switch back to the branch and merge `alpha` into it. Do not push the branch.

On a merge conflict, abort the merge, switch back to the branch, and stop.

## Report

- The merge into `alpha` and the merge back: fast-forward, merge commit, or already up to date, with hashes.
- The commits made, and whether each is signed.
- The push output, verbatim, including any branch-protection notice from GitHub.
- Anything that failed, verbatim.
