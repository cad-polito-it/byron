# ParameterAlternative

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/parameter.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/parameter.py) |
| **Code time** | 25-Dec-2026 14:39:08 |
| **Commit** | [`f5cb4ca`](https://github.com/cad-polito-it/byron/commit/f5cb4ca7b3dc9e1badb1d80ceface7455c5d0ad5) *feat(framework)!: type alternatives by their members, add the + notation (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 16:11:26 |

## Overview

Base class of the parameters that take one of several forms, their `ALTERNATIVES`, which are parameters too, possibly alternatives. The classes are made by [`_parameter_alternative`](../../grammar/parameter/_parameter_alternative.md), through [`alternative([P1, P2])`](../../grammar/frame/alternative.md) or `P1 | P2`. An instance holds a parameter of the current form, unset until the first `mutate`, and takes its value from it. `mutate` is defined by the grammar.

A form may be a local or a global reference (since 25-dec-2026). A reference stores its target in an edge of the genome, so the alternative is fastened to its node as well, whatever its form, and fastens each new form. The rest of the code finds the reference with the property `reference`.

The name does not end with `ABC`, on purpose: each class `Parameter<Name>ABC` gets a generated mutation ([`_parameter_kinds`](../../operators/mutations/_parameter_kinds.md)), while the alternatives have their own operator, [`parameter_alternative_mutation`](../../operators/mutations/parameter_alternative_mutation.md). A mutation of a kind, such as [`parameter_mutation_integer`](../../operators/mutations/parameter_mutation_integer.md), does not see the parameter inside an alternative.

## \_\_init\_\_

Calls the parent constructor, and leaves the form and the node unset.

## \_\_str\_\_

Magic method: prints as the current form, so a reference without a target is `*UNSET*`.

## \_\_format\_\_

Magic method: formats the current form.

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

## reference

A property: the reference that is the current form, at any level, or `None` if the form is not a reference.

## is\_numbered\_at\_dump

A property: whether the current form is numbered at dump.

## fasten

Binds the alternative and its current form, if any, to a node of a genome. A reference gets a new key, as in [`ParameterStructuralABC`](ParameterStructuralABC.md).

```python
def fasten(self, node_reference: NodeReference) -> None:
    self._node_reference = node_reference
    if self._form is not None:
        self._form.fasten(node_reference)
```

## unfastened\_copy

Returns a copy bound to no node, in the same form and with the same key; a reference loses its target. A deep copy would follow the node and copy the whole genome.

```python
def unfastened_copy(self) -> Self:
    new = type(self)()
    new._key = self._key  # as in the copy of a plain parameter
    new._form = None if self._form is None else self._form.unfastened_copy()
    return new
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

Restores the form and its state from the data of `to_json`. If the form is a reference, the alternative must already be fastened and the target must exist, as in [`Individual.from_json`](../individual/Individual.md). Raises [`SerializationError`](../jsonable/SerializationError.md) if they are not valid.

### Pseudocode

```text
form ← ∅ if data.form = ∅, else new instance of ALTERNATIVES[data.form]   # [1]
fasten the form to the node of the alternative, if any; form.from_json(data.parameter)   # [2]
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
            if self._node_reference is not None:  # a target needs the genome
                form.fasten(self._node_reference)
            form.from_json(data['parameter'])
    # [step 3]
    except (KeyError, IndexError, TypeError) as problem:
        raise SerializationError(f"{type(self)!r}: invalid form: {problem}") from problem
    # [step 4]
    self._form = form
```
