# cook_extra_parameters

Function.

| | |
| --- | --- |
| Source | `framework/utilities.py` |
| Code last changed | `cba49b4`, 2026-12-20, version 0.8a2.dev0 (feat(framework)!: cast strings to Auto# macros, default first_macro by target) |
| Page written | 2026-12-24 |


## Overview

Merges the extra parameters of a frame factory with its keywords. The keyword arguments that a factory does not name in its signature reach it in `kwargs`; those starting with `_` are extra parameters, e.g., `sequence([...], _order=1)`, just as `extra_parameters={'_order': 1}`. Returns a new dictionary. Two paranoia checks reject a keyword that does not start with `_` (it was silently ignored before, 20-dec-2026) and a name given both ways; under `-O` the keywords that are not extra parameters are still dropped. Used by [`alternative`](../framework/alternative.md), [`sequence`](../framework/sequence.md), [`bunch`](../framework/bunch.md) and the frame factories.

## Pseudocode

```text
assert every keyword starts with '_'                       # [1]
assert no name is both a keyword and in extra_parameters   # [2]
return extra_parameters ∪ {keywords starting with '_'}     # [3]
```

## Implementation

```python
def cook_extra_parameters(extra_parameters, kwargs) -> dict:
    # [step 1]
    assert all(k.startswith('_') for k in kwargs), (...)
    # [step 2]
    assert not set(extra_parameters or dict()) & set(kwargs), (...)
    # [step 3]
    # under -O, the keywords that are not extra parameters are still dropped
    return dict(extra_parameters or dict()) | {k: v for k, v in kwargs.items() if k.startswith('_')}
```
