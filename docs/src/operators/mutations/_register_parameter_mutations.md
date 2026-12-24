# _register_parameter_mutations

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/mutations.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/mutations.py) |
| **Code time** | 22-Dec-2026 12:51:06 |
| **Commit** | [`c645b63`](https://github.com/cad-polito-it/byron/commit/c645b63a9f57663261f3955f7b4fa4d04bc9993b) *refactor(operators)!: build the parameter mutations from the parameter classes* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Creates a parameter mutation for each kind of [`_parameter_kinds`](_parameter_kinds.md), at the import of the module. Each operator is added to the globals of the module, so it can be imported (`from byron.operators.mutations import parameter_mutation_any`) and used as `byron.op.parameter_mutation_any`; the names are returned, to be appended to `__all__` (`__all__ += _register_parameter_mutations()`). A new `Parameter*ABC` in `byron.classes.parameter` gets its mutation with no list to update, but needs its page in `docs/src/operators/mutations/`, as `test/test_docs_pages.py` checks. Static analyzers do not see the generated names. The operators are registered after the hand-written ones, so the order of registration, which drives the random choices of the EAs, keeps the old operators first.

## Pseudocode

```text
names ← []                                                       # [1]
for (kind, parameter) in _parameter_kinds():                     # [2]
    name ← "parameter_mutation_" + kind                          # [2]
    globals()[name] ← _make_parameter_mutation(parameter, name)  # [3]
    names.append(name)                                           # [3]
return names                                                     # [4]
```

## Implementation

```python
def _register_parameter_mutations() -> list[str]:
    # [step 1]
    names = list()
    # [step 2]
    for kind, parameter in _parameter_kinds():
        name = f'parameter_mutation_{kind}'
        # [step 3]
        globals()[name] = _make_parameter_mutation(parameter, name)
        names.append(name)
    # [step 4]
    return names
```
