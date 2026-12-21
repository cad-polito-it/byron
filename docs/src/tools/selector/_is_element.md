# _is_element

Function, defined in `src/byron/tools/selector.py`.

## Overview

Tells whether an element is an instance of a class, e.g., `Macro`, `FrameABC`, `MacroBunch` or a class made by the framework, or whether its class has a given name. Used by `select_nodes` for the filter `element`.

## Pseudocode

```text
if element is a str: return type(selement) = element  # (1)
return isinstance(selement, element)                # (2)
```

## Steps

1. A name is compared with `==` to the class of the element, which `SElementMeta` makes equal to its id.
2. A class is checked with `isinstance`, so that abstract classes and markers such as `MacroBunch` select all their instances.
