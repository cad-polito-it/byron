# bnf

Factory function, defined in `src/byron/framework/bnf.py`.

## Overview

Creates the class of a frame from one derivation rule in Backus-Naur form: `production` is a list of alternative sequences, each a list of frames, macros or strings. The special frame `SELF` stands for the frame being defined, so the rule can be recursive; this is the only factory that allows recursion. `depth_limit` (default 20, keyword only) is the maximum number of instances of the rule nested in each other: unrolling a deeper one fails with `ByronOperatorFailure`, and the initializer retries (see `_recursive_unroll`); `None` sets no limit, and a recursive rule may then overflow the Python stack, as all of them did before 17-Dec-2026 (known bug H1). The docstring example passes `parameters=`, which should be `extra_parameters=` (PROBLEMS.md L29).

## Pseudocode

```text
assert depth_limit is None or an int ≥ 1                             # (1)
D ← []                                                               # (1)
for E in production:                                                 # (1)
    F ← sequence(E)                                                  # (1)
    F._patch_info(name = 'BNF:' + base_name(F.BYRON_CLASS_NAME) + '#')  # (1)
    D += [F]                                                         # (1)
root ← alternative(D, extra_parameters = extra_parameters)          # (2)
root.DEPTH_LIMIT ← depth_limit                                       # (2)
if name: root._patch_info(custom_class_id = name)                    # (3)
else: root._patch_info(name = 'BNF#')                                # (3)
for F in root.ALTERNATIVES:                                          # (4)
    if SELF ∈ F.SEQUENCE: replace SELF with root in F.SEQUENCE       # (4)
return root                                                          # (5)
```

## Steps

1. Check, with `assert`, that the limit is `None` or a positive integer. Turn each alternative into a sequence frame, and rename it `BNF:<its base name>#n`.
2. Combine the sequences into an alternative frame, with the given extra parameters; each alternative is equally likely. Store the limit in the root as `DEPTH_LIMIT`. It is not part of the signature of the grammar: it decides which individuals are generated, not which ones are valid.
3. Name the root: with `name` the name is also its id, which changes the id after the class was added to `SE_DIRECTORY` (PROBLEMS.md L18); otherwise it gets the automatic name `BNF#n`. The sequences were renamed in the same way in step 1.
4. In every sequence that contains `SELF`, replace it with the root itself, creating the recursion.
5. Return the root.
