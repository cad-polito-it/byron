# SElementMeta

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/selement.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/selement.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 14:29:51 |

## Overview

The metaclass of all the syntactic elements ([`SElement`](SElement.md)). Each class gets a name (`BYRON_CLASS_NAME`), an id (`BYRON_CLASS_ID`, from a counter, so that ids are the same from run to run), tags (`BYRON_CLASS_TAGS`) and a forced parent (`FORCED_PARENT`). It allows comparing a class with a string, which is its id (`type(e) == 'name'`), makes the classes hashable by id, and gives a math-like notation for the elements (see [`docs/notation.md`](../../../notation.md)): `A | B` is an alternative and `A + B` a sequence (operands that are not elements of a framework fall back to Python, e.g., `SElement | None` is still a union).

## name

A property: the name of the Python class.

## \_\_new\_\_

Creates the class and sets its name, a new id `⎨name$n⎬` from `IDS.next('selement')`, empty tags and no forced parent.

```python
def __new__(cls, name: str, *args: Any, **kwargs: Any) -> type:
    new_cls = super().__new__(cls, name, *args, **kwargs)
    new_cls.BYRON_CLASS_NAME = name
    # NOTE[CC]: a counter, not a uuid1, so that the ids are the same from
    # run to run (17-dec-2026)
    new_cls.BYRON_CLASS_ID = f'⎨{name}${IDS.next("selement")}⎬'
    new_cls.BYRON_CLASS_TAGS = tuple()
    new_cls.FORCED_PARENT = None
    return new_cls
```

## \_\_eq\_\_

Compares a class with a string (it is equal if it is its id), or with another element class (equal if the ids are equal); anything else is different.

### Pseudocode

```text
if other is a str: return id = other                              # [1]
if other is not a type: return False                              # [2]
if other is not a subclass of SElement: return False              # [3]
return id = other.id                                              # [4]
```

### Implementation

```python
def __eq__(cls, other: object) -> bool:
    # [step 1]
    # other is a string, let's do the magic
    if isinstance(other, str):
        return cls.BYRON_CLASS_ID == other
    # [step 2]
    # other is an object
    elif not isinstance(other, type):
        return False
    # [step 3]
    # other is a class, but not an SElement
    elif not issubclass(other, SElement):
        return False
    # [step 4]
    else:
        return cls.BYRON_CLASS_ID == other.BYRON_CLASS_ID
```

## \_\_hash\_\_

Magic method: the hash of the id.

## \_\_or\_\_, \_\_ror\_\_

Build the alternative of the operands ([`combine_elements('|', ...)`](../../framework/framework/combine_elements.md)); if the operands are not elements of a framework, they fall back to Python, e.g., a union.

```python
def __or__(cls, other: Any) -> Any:
    from byron.framework.framework import combine_elements

    frame = combine_elements('|', cls, other)
    return frame if frame is not NotImplemented else super().__or__(other)
```

## \_\_add\_\_, \_\_radd\_\_

Build the sequence of the two operands ([`combine_elements('+', ...)`](../../framework/framework/combine_elements.md)).

## \_\_repr\_\_

Magic method: the name of the class.

## baptize

Gives the class a custom name, which becomes its id as well, so that it can be referenced by that string, e.g., in [`global_reference(target='name')`](../../framework/parameter_structural_global/global_reference.md). If the class is in `SE_DIRECTORY` (the set where frames are looked up by name), it is listed again under its new id, since the set hashes the classes by their ids. Giving a class its own name again does nothing. It raises [`ByronError`](../../user_messages/exception/ByronError.md), with or without `-O`, if another element of `SE_DIRECTORY` already has that name.

### Pseudocode

```text
if id = name: return                                                               # [1]
if some element of SE_DIRECTORY equals name: fail                                  # [2]
listed ← cls ∈ SE_DIRECTORY; if listed: rebuild the set without cls               # [3]
_patch_info(custom_class_id = name)                                                # [4]
if listed: add cls to SE_DIRECTORY again                                           # [5]
```

### Implementation

```python
def baptize(cls, name: str) -> None:
    # [step 1]
    if cls.BYRON_CLASS_ID == name:
        return
    # [step 2]
    # `==`: an element equals its id
    if any(e == name for e in SE_DIRECTORY):
        raise ByronError(
            f"name {name!r} is already taken: expected a new name"
            + " — use another name, or restart the process (e.g., the kernel of the notebook) to define it again"
        )
    # [step 3]
    # a rebuild, not `remove`, works even if the id was changed before
    listed = any(e is cls for e in SE_DIRECTORY)
    if listed:
        others = {e for e in SE_DIRECTORY if e is not cls}
        SE_DIRECTORY.clear()
        SE_DIRECTORY.update(others)
    # [step 4]
    cls._patch_info(custom_class_id=name)
    # [step 5]
    if listed:
        SE_DIRECTORY.add(cls)
```

## \_patch\_info

Sets the name, the kind and the tags of the class, used by the factories of the framework and by the ready-made classes. With `custom_class_id` the id is replaced (the name is then that id, in `❰ ❱`, otherwise in `❬ ❭`); a name that ends with `#` gets a number from the counters (`FrameSequence#3`). The kind defaults to [`Macro`](../macro/Macro.md) or `Frame`, the tag to `framework` (`parameter` for a parameter), and the tags always start with `byron`.

### Pseudocode

```text
if custom_class_id: id ← it; brackets ❰❱; name ← it (no other name allowed)       # [1]
else: brackets ❬❭                                                                 # [1]
name ← the class name if none; if it ends with '#': add a number                 # [2]
kind, tag ← defaults for a Macro, a FrameABC or a ParameterABC                    # [3]
BYRON_CLASS_NAME ← kind + bracket + name + bracket, or just name                  # [4]
BYRON_CLASS_TAGS ← ('byron', *tags)                                               # [5]
```

### Implementation

```python
def _patch_info(
    cls,
    *,
    name: str | None = None,
    kind: str | None = None,
    tag: str | Sequence[str] = (),
    custom_class_id: str | None = None,
) -> None:
    from byron.classes.frame import FrameABC
    from byron.classes.macro import Macro
    from byron.classes.parameter import ParameterABC

    # [step 1]
    if custom_class_id:
        cls.BYRON_CLASS_ID = custom_class_id
        B = '❰❱'
        assert not name, f"{PARANOIA_VALUE_ERROR}: Cannot specify 'name' if 'custom_class_id'"
        name = custom_class_id
    else:
        B = '❬❭'
    # [step 2]
    if not name:
        name = cls.__name__
    if name[-1] == '#':
        name += str(IDS.next(f'name:{name}'))  # NOTE[CC]: see ids.py (17-dec-2026)
    # [step 3]
    if issubclass(cls, Macro):
        if not kind:
            kind = 'Macro'
        if not tag:
            tag = FRAMEWORK
    elif issubclass(cls, FrameABC):
        if not kind:
            kind = 'Frame'
        if not tag:
            tag = FRAMEWORK
    elif issubclass(cls, ParameterABC):
        if not tag:
            tag = 'parameter'
    # [step 4]
    if kind:
        cls.BYRON_CLASS_NAME = f'{kind}{B[0]}{name}{B[1]}'
    else:
        cls.BYRON_CLASS_NAME = name
    # [step 5]
    if not tag:
        tag = ['byron']
    elif isinstance(tag, str):
        tag = ['byron', tag]
    else:
        tag = ['byron'] + list(tag)
    cls.BYRON_CLASS_TAGS = tuple(tag)
```

## force\_parent

Sets the class that must be the parent of the element in the structure tree (`FORCED_PARENT`).
