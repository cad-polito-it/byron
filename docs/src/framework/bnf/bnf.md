# bnf

> **OUTDATED:** the code changed after this note was written. Run `/describe-function bnf` to update it.

Factory function, defined in `src/byron/framework/bnf.py`.

## Overview

Creates the class of a frame from one derivation rule in Backus-Naur form: `production` is a list of alternative sequences, each a list of frames, macros or strings. The special frame `SELF` stands for the frame being defined, so the rule can be recursive; this is the only factory that allows recursion. `depth_limit` (default 20, keyword only) is the maximum number of instances of the rule nested in each other: unrolling a deeper one fails with `ByronOperatorFailure`, and the initializer retries (see `_recursive_unroll`); `None` sets no limit, and a recursive rule may then overflow the Python stack, as all of them did before 17-Dec-2026 (known bug H1). Extra parameters are given as keywords starting with `_` (e.g., `_text_after_macro=''`, since 20-Dec-2026) or in `extra_parameters`; any other unexpected keyword fails a paranoia check in `alternative`.

## Pseudocode

```text
assert depth_limit is None or an int ≥ 1                             # (1)
D ← []                                                               # (1)
for E in production:                                                 # (1)
    F ← sequence(E)                                                  # (1)
    F._patch_info(name = 'BNF:' + base_name(F.BYRON_CLASS_NAME) + '#')  # (1)
    D += [F]                                                         # (1)
root ← alternative(D, name = name, extra_parameters = extra_parameters, **kwargs)  # (2)
root.DEPTH_LIMIT ← depth_limit                                       # (2)
if not name: root._patch_info(name = 'BNF#')                         # (3)
for F in root.ALTERNATIVES:                                          # (4)
    if SELF ∈ F.SEQUENCE: replace SELF with root in F.SEQUENCE       # (4)
return root                                                          # (5)
```

## Steps

1. Check, with `assert`, that the limit is `None` or a positive integer. Turn each alternative into a sequence frame, and rename it `BNF:<its base name>#n`.
2. Combine the sequences into an alternative frame, with the given name and extra parameters, both from `extra_parameters` and from the keywords, which `alternative` cooks with `cook_extra_parameters`; the name is checked by `alternative`, which raises `ByronError` if a frame with the same name already exists; each alternative is equally likely. Store the limit in the root as `DEPTH_LIMIT`. It is not part of the signature of the grammar: it decides which individuals are generated, not which ones are valid.
3. Without `name`, give the root the automatic name `BNF#n`, which does not change its id. Before 18-Dec-2026 the name was set here, after the class was added to `SE_DIRECTORY`, which changed its id: two `bnf` frames with the same name could coexist, and a lookup by name returned either (M20 and L18). The sequences were renamed in the same way in step 1.
4. In every sequence that contains `SELF`, replace it with the root itself, creating the recursion.
5. Return the root.
