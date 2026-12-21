# NodeView.typepath

Cached property of `NodeView`, defined in `src/byron/classes/node_view.py`.

## Overview

The TypePath of the node: the classes of the elements along its path, from the `MacroZero` of node zero down to the node itself (see **TypePath** in `docs/terminology.md`). It holds the same classes as the `_typepath` tag, but needs no `provide_tags`. It is cached at the first access. Used by `_context`, hence by the crossovers `macro_bunch_*` and `swap_frame_*`, and by `group_selements` and `group_parameters_on_classpath`.

## Pseudocode

```text
return tuple(type(v.selement) for v ∈ self.path)  # (1)
```

## Steps

1. Take the views of `path` and return the classes of their elements, as a tuple.
