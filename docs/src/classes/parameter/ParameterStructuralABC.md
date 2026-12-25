# ParameterStructuralABC

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/parameter.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/parameter.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 16:11:27 |

## Overview

Base class of the structural parameters: those whose value is a node of the genome. The value is not stored in the parameter, but in a `LINK` edge from the node of the macro to the target, whose key is the key of the parameter; the parameter therefore needs to be *fastened* to a [`NodeReference`](../node_reference/NodeReference.md) before its value is used. Subclasses: local references, global references and frame parameters.

## `__init__`

Initializes as [`ParameterABC`](ParameterABC.md), not fastened.

```python
def __init__(self) -> None:
    super().__init__()
    self._node_reference = None
```

## `reference`

Property: the parameter itself.

## `unfastened_copy`

Returns a new parameter of the same class, neither fastened nor with a target: a deep copy would copy the whole genome.

## `fasten`

Fastens the parameter to the node of a macro, and gives it a new key, so that a copy of a genome never shares edge keys with the original. The old value, if any, is removed before and set again after the key change, to move the edge. Asserts that the argument is a [`NodeReference`](../node_reference/NodeReference.md) to a node in a `MultiDiGraph`.

### Pseudocode

```text
assert node_reference is valid                          # [1]
store node_reference                                    # [2]
old ← value; if old: value ← None                       # [3]
key ← new key                                           # [4]
if old: value ← old                                     # [5]
```

### Implementation

```python
def fasten(self, node_reference: NodeReference) -> None:
    # [step 1]
    assert check_valid_type(node_reference, NodeReference)
    assert check_valid_type(node_reference.graph, MultiDiGraph)
    assert check_valid_type(node_reference.node, int)
    assert node_reference.node in node_reference.graph, ...
    # [step 2]
    self._node_reference = node_reference
    # [step 3]
    # the edge of the old key is removed
    old_value = self.value
    if old_value:
        self.value = None
    # [step 4]
    self._key = ParameterABC.generate_new_key()
    # [step 5]
    # the edge is created with the new key
    if old_value:
        self.value = old_value
```

## `unfasten`

Forgets the node reference; the edge stays in the graph.

## `to_json`

Returns the target node as `{'target': node}` (`None` if unset).

## `from_json`

Restores the target. The parameter must already be fastened and the target must exist in the graph; otherwise [`SerializationError`](../jsonable/SerializationError.md) is raised.

```python
def from_json(self, data: dict) -> None:
    from byron.classes.node import Node

    target = data.get('target')
    if target is not None and Node(target) not in self.graph:
        raise SerializationError(f"{type(self)!r}: the target node {target} does not exist")
    self.value = None if target is None else Node(target)
```

## `graph`

Property: the genome the parameter is fastened to; asserts it is fastened.

## `node`

Property: the node of the macro that holds the parameter; asserts it is fastened.

## `is_fastened`

Property: `True` if the parameter has a node reference.

## `value`

Property and setter. The getter reads the target from the genome: the end of the first edge out of the node with the key of the parameter, or `None`. The setter accepts a node or a [`NodeReference`](../node_reference/NodeReference.md) (of the same graph), removes the old edge and adds a `LINK` edge with the key of the parameter.

### Pseudocode

```text
getter: assert fastened                                          # [1]
        return target of the out-edge with key = self.key, or ∅  # [2]
setter: old ← value                                              # [3]
        target_node ← target.node if NodeReference else target   # [3]
        if old ≠ ∅: remove edge (node, old, key)                 # [4]
        if target_node ≠ ∅: add LINK edge (node, target_node, key)   # [5]
```

### Implementation

```python
@property
def value(self):
    # [step 1]
    assert self.is_fastened, ...
    if self._node_reference is None:
        return None
    # [step 2]
    return next(
        (v for u, v, k in self._node_reference.graph.edges(self._node_reference.node, keys=True) if k == self.key), None
    )


@value.setter
def value(self, target) -> None:
    # [step 3]
    old_target_node = self.value
    if isinstance(target, NodeReference):
        target_node = target.node
        assert target.graph == self._node_reference.graph, f"{PARANOIA_VALUE_ERROR}: Graph mismatch"
    else:
        target_node = target
    # [step 4]
    if old_target_node is not None:
        self._node_reference.graph.remove_edge(self._node_reference.node, old_target_node, self.key)
    # [step 5]
    if target_node is not None:
        self._node_reference.graph.add_edge(self._node_reference.node, target_node, key=self.key, _type=LINK)
```

## `__str__`

Magic method: formats with an empty specification.

## `__format__`

Magic method: formats the target node, or writes `*UNSET*` if there is none.

## `is_correct`

Tells whether a value may be assigned: false if the parameter is not fastened or has no target; otherwise it asserts that the argument is an `int` and returns true (a `TODO` notes that no further check is made).

```python
def is_correct(self, obj) -> bool:
    if not self.is_fastened:
        return False
    target = self.value
    if target is None:
        return False
    assert check_valid_type(obj, int)
    return True
```
