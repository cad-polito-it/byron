# _parameter_kinds

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/mutations.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/mutations.py) |
| **Code time** | 22-Dec-2026 12:51:06 |
| **Commit** | [`c645b63`](https://github.com/cad-polito-it/byron/commit/c645b63a9f57663261f3955f7b4fa4d04bc9993b) *refactor(operators)!: build the parameter mutations from the parameter classes* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Lists the kinds of parameters that get a mutation of their own: the classes `Parameter<Name>ABC` defined in `byron.classes.parameter` ([`ParameterABC`](../../classes/parameter/ParameterABC.md) excluded), in the order of their definition, each named by `<Name>` in snake case (e.g., [`local_reference`](../../framework/parameter_structural_local/local_reference.md) for [`ParameterLocalReferenceABC`](../../classes/parameter/ParameterLocalReferenceABC.md)); then `('any', ParameterABC)`. Only that module is read: the subclasses of `ParameterABC` also include the classes the framework creates while a script runs, in an order that depends on the script. The order of the result drives the order of registration of the operators, and so the random choices of the EAs. Used by [`_register_parameter_mutations`](_register_parameter_mutations.md).

## Implementation

```python
def _parameter_kinds() -> list[tuple[str, type[ParameterABC]]]:
    from byron.classes import parameter as module

    # the namespace of a module keeps the order of the definitions
    kinds = [
        (re.sub(r'(?<!^)(?=[A-Z])', '_', match[1]).lower(), obj)
        for name, obj in vars(module).items()
        if isinstance(obj, type)
        and issubclass(obj, ParameterABC)
        and obj is not ParameterABC
        and obj.__module__ == module.__name__
        and (match := re.fullmatch(r'Parameter(\w+)ABC', name))
    ]
    return [*kinds, ('any', ParameterABC)]
```
