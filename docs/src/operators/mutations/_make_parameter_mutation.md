# _make_parameter_mutation

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/mutations.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/mutations.py) |
| **Code time** | 22-Dec-2026 12:51:06 |
| **Commit** | [`c645b63`](https://github.com/cad-polito-it/byron/commit/c645b63a9f57663261f3955f7b4fa4d04bc9993b) *refactor(operators)!: build the parameter mutations from the parameter classes* |
| **Doc time** | 24-Dec-2026 14:39:09 |

## Overview

Creates the genetic operator that mutates one parameter of a type: a function that calls [`_parameter_mutation`](_parameter_mutation.md) with `parameter`, named `name` (`parameter_mutation_<kind>`) before it is registered, since [`genetic_operator`](../../registry/genetic_operator.md) registers it by module and qualified name, with a one-line docstring. It is registered with `num_parents=1`. Used by [`_register_parameter_mutations`](_register_parameter_mutations.md).

## Pseudocode

```text
operator(parent, strength) ← _parameter_mutation(parent, strength, parameter)   # [1]
operator.__name__, __qualname__ ← name; operator.__doc__ ← description          # [2]
return genetic_operator(num_parents=1)(operator)                                # [3]
```

## Implementation

```python
def _make_parameter_mutation(parameter, name) -> Callable[..., list[Individual]]:
    # [step 1]
    def operator(parent: Individual, strength: float = 1.0) -> list[Individual]:
        return _parameter_mutation(parent, strength=strength, parameter=parameter)

    # [step 2]
    operator.__name__ = operator.__qualname__ = name
    operator.__doc__ = (
        f"Mutates one random {parameter.__name__} parameter of a clone of the parent (see `_parameter_mutation`)."
    )
    # [step 3]
    return genetic_operator(num_parents=1)(operator)
```
