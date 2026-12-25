# make_shared_parameter

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/shared.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/shared.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 16:11:27 |

## Overview

Class factory: returns the class of a parameter shared in a genome, wrapping a parameter class. All the instances of the class in a genome have the same value: the first one bound to the genome, the owner, changes it, and the others follow. Each genome has its own value (stored in the graph under `ATTRIBUTE_SHARED`), and a clone gets a copy of it. Instances that are not in a genome share one value too (`unbound`). The class is named `Shared❬Name❭`. A paranoia check rejects the references, and the alternatives with a reference among their forms ([`_holds_references`](_holds_references.md)): a target belongs to its own node.

Only the owner mutates, assigns or restores the value; the others ignore those calls. `to_json` and `from_json` delegate to the wrapped parameter, so a checkpoint keeps the sigma of a shared float and the symbols of a shared array (fixed 22-dec-2026). The nested functions and properties are described below, in the order of the class.

## Pseudocode

```text
assert parameter is not, nor may become, a reference         # [1]
unbound ← _SharedValue(parameter())                          # [1]
T ← new ParameterSharedABC subclass wrapping parameter       # [2]
    bind(genome): value of T in the genome (create if absent); owner ← self if none   # [3]
    pass_ownership(genome): if owner, give it to the next instance of T bound to the value   # [4]
    _value_holder: self._shared, or unbound if not in a genome   # [5]
    value: get/set the value of the wrapped parameter (set: owner only)   # [6]
    is_owner, mutate, is_correct, to_json, from_json: delegate   # [7]
name T "Shared❬parameter❭"; return T                          # [8]
```

## Implementation

```python
def make_shared_parameter(parameter):
    # [step 1]
    assert not _holds_references(parameter), (
        f"{PARANOIA_TYPE_ERROR}: reference in the shared parameter {parameter!r}:"
        + " expected a parameter that does not depend on its node"
    )
    # the value of the instances that are not in a genome
    unbound = _SharedValue(parameter())

    # [step 2]
    class T(ParameterSharedABC):
        __slots__ = ['_shared']
        WRAPPED = parameter

        def __init__(self) -> None:
            super().__init__()
            self._shared = None

        def bind(self, genome: MultiDiGraph) -> None:
            # [step 3]
            # the first instance bound to a genome creates the value and owns it
            values = genome.graph.setdefault(ATTRIBUTE_SHARED, dict())
            if T not in values:
                values[T] = _SharedValue(parameter())
            self._shared = values[T]
            if self._shared.owner is None:
                self._shared.owner = self

        def pass_ownership(self, genome: MultiDiGraph) -> None:
            # [step 4]
            # the new owner is the first other instance, in graph order; with
            # none left, the next one bound takes it
            if not self.is_owner:
                return
            self._shared.owner = next(
                (
                    p
                    for n in genome
                    for p in genome.nodes[n].values()
                    if isinstance(p, T) and p is not self and p._shared is self._shared
                ),
                None,
            )

        @property
        def _value_holder(self) -> _SharedValue:
            # [step 5]
            if self._shared is None:
                # not in a genome: share the value of the unbound instances
                self._shared = unbound
                if unbound.owner is None:
                    unbound.owner = self
            return self._shared

        @property
        def value(self):
            # [step 6]
            return self._value_holder.parameter.value

        @value.setter
        def value(self, new_value) -> None:
            if self.is_owner:
                self._value_holder.parameter.value = new_value

        @property
        def is_owner(self) -> bool:
            # [step 7]
            return self._value_holder.owner is self

        def mutate(self, strength: float = 1.0) -> None:
            if self.is_owner:
                self._value_holder.parameter.mutate(strength)

        def is_correct(self, obj) -> bool:
            return self._value_holder.parameter.is_correct(obj)

        # NOTE[CC]: fix, only the value was saved, so a checkpoint lost the sigma of a shared float
        # and the symbols of a shared array; now the wrapped parameter saves and restores itself (22-dec-2026)
        def to_json(self) -> dict:
            return self._value_holder.parameter.to_json()

        def from_json(self, data: dict) -> None:
            if self.is_owner:
                self._value_holder.parameter.from_json(data)

    # [step 8]
    T._patch_info(name=f"Shared❬{unbound.parameter.__class__.__name__}❭")
    return T
```
