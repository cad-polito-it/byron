# _genome

Function, defined in `src/byron/cli.py`.

## Overview

Rebuilds the genome of a saved individual for the images of `export`, without the grammar, with the nodes numbered by `ids` (the canonic ids of `_canonic_ids`, or the saved ones): a `MultiDiGraph` with the `_type` of each node (`MACRO` or `FRAME`, from the kind of its element in the description of the grammar; node zero is a macro, as in an `Individual`) and of each edge (`FRAMEWORK` for the children, in their order, `LINK` for the targets of the references). It also returns the color of each node, one per element of the grammar, and the text of each macro (`_macro_text`). Used by `_draw`, with `forest_figure` and `lgp_figure`.

## Pseudocode

```text
for each saved node:                                                 # (1)
    add ids[id], MACRO or FRAME by the kind of its element              # (1)
    color ← index of its element, in order of appearance             # (2)
    if a macro: texts[n] ← _macro_text(elements, node, ids)           # (3)
for each saved node:                                                 # (4)
    add a FRAMEWORK edge to each child, in order                     # (4)
    add a LINK edge to the target of each reference                  # (4)
return G, colors, texts                                              # (5)
```

## Steps

1. Add the nodes, with their type from the description of the grammar.
2. Give each element its own color index, in order of appearance.
3. Rebuild the text of each macro.
4. Add the edges: the children first, in order, so that the structure keeps the order of the phenotype, then the references.
5. Return the genome, the colors and the texts.
