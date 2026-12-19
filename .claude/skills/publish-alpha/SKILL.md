---
name: publish-alpha
description: Merge the current branch into alpha in the Byron repo, commit if the merge needs it, push alpha to origin, and switch back to the original branch. Use it when the user runs /publish-alpha or asks to publish the current branch to alpha.
model: haiku
effort: low
---

# Publish alpha

Work in `~/Repos/byron`. The remote is `origin`, the default branch is `alpha`.

Run the git steps through a subagent, as the `github` skill requires, unless the user has already asked for the operation directly. Follow these rules for every commit:

- No `Co-Authored-By: Claude` or other Claude attribution trailer.
- Do not pass `-S` or `--gpg-sign`, and do not change any signing setting. If signing fails, commit with `--no-gpg-sign` and report which commit is unsigned and why.
- Never `--amend`, `--no-verify`, force-push, reset, or rebase.

## Steps

0. Commit and push the current branch first. Record the branch with `git branch --show-current`; stop if it is `alpha` or detached. If `git status --short` shows changes, stage them by name (never `git add -A`), commit them with a Conventional Commits message written from the diff, and push the branch with `git push origin <branch>`. If the push is rejected, do not force; report the verbatim output and stop.
1. Record the original branch: `git branch --show-current`. Stop if it is `alpha` or detached.
2. Check the tree: `git status --short`. It must be clean now; if not, stop and report.
3. Fetch: `git fetch origin`.
4. Switch to alpha and bring it up to date: `git checkout alpha`, then `git pull --ff-only origin alpha`. Stop if the pull is not a fast-forward.
5. Merge the original branch: `git merge --no-edit <original>`. If there is a conflict, run `git merge --abort`, switch back to the original branch, and report the conflicting files with a summary of each side. Do not resolve a conflict that needs a judgment about the code.
6. If the merge stopped with staged changes that a commit must finish, commit them with a Conventional Commits message written from the diff, following `~/Repos/programmer-zendo/git-commit.md`. If the merge already committed, do nothing.
7. Push: `git push origin alpha`. If it is rejected, do not force; report the verbatim output.
8. Switch back: `git checkout <original>`.

## Report

- The original branch, and the final branch after step 8.
- The merge result: fast-forward, merge commit, or already up to date, with the commit hashes.
- Each commit made in this run: hash, subject, and whether it is signed (`git log -1 --format='%h %G?' <hash>`).
- The push command and its verbatim output.
- Anything that failed, verbatim.
