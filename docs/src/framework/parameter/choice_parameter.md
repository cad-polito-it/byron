# choice_parameter

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/parameter.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/parameter.py) |
| **Code time** | 22-Dec-2026 12:51:06 |
| **Commit** | [`c645b63`](https://github.com/cad-polito-it/byron/commit/c645b63a9f57663261f3955f7b4fa4d04bc9993b) *refactor(operators)!: build the parameter mutations from the parameter classes* |
| **Doc time** | 24-Dec-2026 13:20:07 |

## Overview

Class factory: a choice parameter, whose value is one of a fixed collection of alternatives. Paranoia checks require a non-empty collection of hashable, distinct values of the same type as the first, and a hint warns if there are more than 999 alternatives (an integer parameter is better). The alternatives are sorted (by text if they cannot be compared), so the class does not depend on the order given, and equal sets give the same class ([`_choice_parameter`](_choice_parameter.md) is cached).

## Pseudocode

```text
assert alternatives is a non-empty collection of distinct, hashable, same-type values   # [1]
assert check_size() (hint above 999)                                                    # [1]
sort the alternatives; by str if not comparable                                         # [2]
return _choice_parameter(sorted, their types)                                           # [3]
```

## Implementation

```python
def choice_parameter(alternatives: Collection[Hashable]) -> type[ParameterChoiceABC]:
    def check_size() -> bool: ...  # hint if len(alternatives) > 999

    # [step 1]
    assert check_valid_type(alternatives, Collection)
    alternatives = tuple(alternatives)
    assert check_valid_length(alternatives, 1)
    assert all(check_valid_type(e, Hashable) for e in alternatives)
    assert check_no_duplicates(alternatives)
    assert all(check_valid_type(e, type(alternatives[0])) for e in alternatives)
    assert check_size()
    # [step 2]
    try:
        alternatives_sorted = sorted(alternatives)
    except TypeError:
        # Yeuch, can't sort it directly
        alternatives_sorted = sorted(alternatives, key=lambda e: str(e))
    # [step 3]
    return _choice_parameter(tuple(alternatives_sorted), tuple(type(a) for a in alternatives_sorted))
```
