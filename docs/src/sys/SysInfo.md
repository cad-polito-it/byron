# SysInfo

Class.

| | |
| --- | --- |
| Source | `sys.py` |
| Code last changed | `f2809cb`, 2026-12-19, version 0.8a1.dev68 (style: annotate src and examples with types) |
| Page written | 2026-12-24 |

## Overview

The object behind `byron.sys.SYSINFO`: it shows what is registered in Byron. One instance is created when the module is imported, and in paranoia mode the module asserts that it is created once.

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
if object is a str: object ← the operator or fitness function of that name; fail with KeyError if none   # [1]
if object is a genetic operator: print it and its stats                                                  # [2]
else: print its Python type                                                                              # [3]
```

### Implementation

```python
def show(self, object: Any) -> None:
    # [step 1]
    if isinstance(object, str):
        known = {o.__name__: o for o in [*get_operators(), *registry.FITNESS_FUNCTIONS.values()]}
        if object not in known:
            raise KeyError(object)
        object = known[object]

    # [step 2]
    if hasattr(object, '_byron_') and object.type == GENETIC_OPERATOR:
        print(f"Genetic operator: {object}")
        print(f"  {object.stats}")
    # [step 3]
    else:
        print(f"Python object: {type(object)}")
```
