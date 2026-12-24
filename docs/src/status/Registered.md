# Registered

| 🖌️ |  |
| --- | --- |
| **Source** | [`status.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/status.py) |
| **Code time** | 19-Dec-2026 10:07:31 |
| **Commit** | [`f2809cb`](https://github.com/cad-polito-it/byron/commit/f2809cb94e8c306a05d4d4b1978b82c04d74bbc1) *style: annotate src and examples with types* |
| **Doc time** | 24-Dec-2026 12:54:46 |

## Overview

The object behind `byron.status.REGISTERED`: it shows what is registered in Byron. One instance is created when the module is imported, and in paranoia mode the module asserts that it is created once.

## \_\_init\_\_

Does nothing.

## genetic\_operators

A property: a [`View`](View.md) of all the genetic operators, built-in and registered, by name ([`get_operators`](get_operators.md)).

```python
@property
def genetic_operators(self) -> View:
    return View({op.__name__: op for op in get_operators()})
```

## fitness\_functions

A property: a [`View`](View.md) of all the registered fitness functions, by name.

```python
@property
def fitness_functions(self) -> View:
    return View({f.__name__: f for f in registry.FITNESS_FUNCTIONS.values()})
```

## show

Prints some information about a Byron object: for a genetic operator, its name and statistics; for anything else, its Python type. The name of an operator or of a fitness function may be used instead of the object; an unknown name raises `KeyError`.

### Pseudocode

```text
if target is a str: target ← the operator or fitness function of that name; fail with KeyError if none   # [1]
if target is a genetic operator: print it and its stats                                                  # [2]
else: print its Python type                                                                              # [3]
```

### Implementation

```python
def show(self, target: Any) -> None:
    # [step 1]
    if isinstance(target, str):
        known = {o.__name__: o for o in [*get_operators(), *registry.FITNESS_FUNCTIONS.values()]}
        if target not in known:
            raise KeyError(target)
        target = known[target]

    # [step 2]
    if hasattr(target, '_byron_') and target.type == GENETIC_OPERATOR:
        print(f"Genetic operator: {target}")
        print(f"  {target.stats}")
    # [step 3]
    else:
        print(f"Python object: {type(target)}")
```
