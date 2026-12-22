# cook_extra_parameters

Function, defined in `src/byron/framework/utilities.py`.

## Overview

Merges the extra parameters of a frame factory, given in the dictionary `extra_parameters`, with its unexpected keyword arguments, `kwargs`: those its signature does not name. A keyword starting with `_` is an extra parameter, so `sequence([...], _order=1)` means `sequence([...], extra_parameters={'_order': 1})`, as in `macro()`. Any other unexpected keyword, e.g., the typo `max_instance=3`, fails a paranoia check; the legal keywords of the factory (`name`, `max_instances`, …) never reach `kwargs`. Used by `alternative` (thus by `bnf`), `sequence` and `bunch`. Added on 20-Dec-2026; before, the factories ignored their `kwargs`.

## Pseudocode

```text
assert every key of kwargs starts with '_'                                # (1)
assert no key is both in extra_parameters and in kwargs                   # (2)
return dict(extra_parameters or {}) | {k: v | (k, v) ∈ kwargs, k starts with '_'}  # (3)
```

## Steps

1. In paranoia mode, reject a keyword whose name does not start with `_`, with a `PARANOIA_TYPE_ERROR` that names it.
2. In paranoia mode, reject an extra parameter given both as a keyword and in `extra_parameters`, with a `PARANOIA_VALUE_ERROR` that names it.
3. Return a new dictionary, so the caller's one is never changed, with the extra parameters of both sources. Under `-O`, the keywords that do not start with `_` are still dropped.
