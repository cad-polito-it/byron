# ParameterAlternative

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/parameter.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/parameter.py) |
| **Code time** | — |
| **Commit** | — *not committed (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 14:29:51 |

## Overview

Base class of the parameters that take one of several forms, their `ALTERNATIVES`, which are parameters too, possibly alternatives. The classes are made by [`_parameter_alternative`](../../framework/parameter/_parameter_alternative.md), through [`alternative([P1, P2])`](../../framework/framework/alternative.md) or `P1 | P2`. An instance holds a parameter of the current form, unset until the first `mutate`, and takes its value from it. `mutate` is defined by the framework.

The name does not end with `ABC`, on purpose: each class `Parameter<Name>ABC` gets a generated mutation ([`_parameter_kinds`](../../operators/mutations/_parameter_kinds.md)), while the alternatives have their own operator, [`parameter_alternative_mutation`](../../operators/mutations/parameter_alternative_mutation.md). A mutation of a kind, such as [`parameter_mutation_integer`](../../operators/mutations/parameter_mutation_integer.md), does not see the parameter inside an alternative.

## \_\_init\_\_

Calls the parent constructor, and leaves the form unset.

## change\_form

Abstract: gives the parameter another form, with a random value.

## form

A property: the current form, a parameter, or `None`.

## levels

A property: the alternatives nested in each other, from this one to the innermost.

```python
@property
def levels(self) -> list[ParameterAlternative]:
    return [self, *(self._form.levels if isinstance(self._form, ParameterAlternative) else ())]
```

## value

A property: the value of the current form, or `None` if it is not set. The setter sets the value of the form, which must be set (paranoia check).

## is\_correct

Tells whether a value is correct for the current form; false if there is no form.

## run\_paranoia\_checks

Checks that there is a form, and runs its checks.

## to\_json

Returns the index of the form in `ALTERNATIVES` and the data of the parameter, e.g., `{"form": 1, "parameter": 42}`; the index is `None` if there is no form.

```python
def to_json(self) -> dict:
    if self._form is None:
        return {'form': None}
    return {'form': self.ALTERNATIVES.index(type(self._form)), 'parameter': self._form.to_json()}
```

## from\_json

Restores the form and its state from the data of `to_json`. Raises [`SerializationError`](../jsonable/SerializationError.md) if they are not valid.

### Pseudocode

```text
form ← ∅ if data.form = ∅, else new instance of ALTERNATIVES[data.form]   # [1]
form.from_json(data.parameter), if there is a form                       # [2]
if the data are malformed: fail with SerializationError                  # [3]
set the form                                                             # [4]
```

### Implementation

```python
def from_json(self, data: dict) -> None:
    try:
        # [step 1]
        form = None if data['form'] is None else self.ALTERNATIVES[data['form']]()
        # [step 2]
        if form is not None:
            form.from_json(data['parameter'])
    # [step 3]
    except (KeyError, IndexError, TypeError) as problem:
        raise SerializationError(f"{type(self)!r}: invalid form: {problem}") from problem
    # [step 4]
    self._form = form
```
