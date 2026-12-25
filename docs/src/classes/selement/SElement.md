# SElement

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/selement.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/selement.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 14:29:51 |

## Overview

The syntactic element (SElement): the building block of the syntax of an individual, the common ancestor of the macros, the frames and the parameters. Its metaclass is [`SElementMeta`](SElementMeta.md). An element can check the validity of the references to nodes through checks added dynamically to the class with `add_node_check` (`NODE_CHECKS`, an immutable tuple, to avoid aliasing between classes); all of them are called from an instance with `is_valid(node_reference)`. The class attribute `BYRON_OPERATOR` holds the operator, `|` or `+`, and the id of an element built by [`combine_elements`](../../framework/framework/combine_elements.md), and is `None` for the others.

## \_\_repr\_\_

Magic method: the tags, the class and the address, e.g., `<byron.framework.Macro❬x❭ at 0x…>`.

## \_\_eq\_\_, \_\_hash\_\_

Magic methods: identity of the instances (`id`); a `todo` in the source asks whether the hash should be of `self`.

## add\_node\_check

A class method: adds a check function of a node reference to the class, by building a new tuple.

```python
@classmethod
def add_node_check(cls, function: Callable) -> None:
    cls.NODE_CHECKS = tuple([*cls.NODE_CHECKS, function])
```

## is\_valid

Checks the validity of a [`NodeReference`](../node_reference/NodeReference.md): true if every check of the class accepts it (no checks give `True`; `node` may be `None` if the class has none).

```python
def is_valid(self, node: NodeReference | None = None) -> bool:
    return all(f(node) for f in self.__class__.NODE_CHECKS)
```

## \_is\_valid\_debug

Like `is_valid`, but it runs all the checks and logs, at DEBUG, each one that fails.

## shannon

A property that the subclasses define: the list of the symbols of the element for the entropy of the population; the base raises `NotImplementedError`.
