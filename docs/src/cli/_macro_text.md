# _macro_text

Function, defined in `src/byron/cli.py`.

## Overview

Rebuilds the text of a macro node of a saved individual from the description of the grammar in the checkpoint, without the grammar itself: the `text` of its element, filled with the values of its parameters. Nodes are named as in the dump, `n` and their id in `ids`, so `{_node}` becomes e.g. `n42`; a reference shows the name of its target (`?` without one), a choice the alternative at its saved `index`, and other parameters their `value`. A placeholder that cannot be filled is left as it is (`_Missing`), and a text that cannot be formatted is returned as it is. Used by `_genome` for the labels of the LGP images of `export`.

## Pseudocode

```text
element ← elements[node.element]                                    # (1)
values ← _Missing(_node = 'n' + ids[node.id])                        # (2)
for each parameter (key, p) of the node:                             # (3)
    target → 'n' + ids[target] (or '?');  index → alternative;  value → value
return element.text.format_map(values), or element.text on errors    # (4)
```

## Steps

1. Take the description of the element of the node.
2. Name the node as the dump does.
3. Give each parameter the text it shows in the dump: the name of the target of a reference, the alternative of a choice, or the value.
4. Fill in the text of the macro, leaving unknown placeholders, or return the text unchanged if it cannot be formatted.
