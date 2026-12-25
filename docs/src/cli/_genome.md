# _genome

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 24-Dec-2026 12:55:07 |
| **Commit** | [`12a1bf8`](https://github.com/cad-polito-it/byron/commit/12a1bf81ff14415007b703fa8617a1272e9fe748) *feat(cli): pick the most recent checkpoint by time, then generation (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 16:11:27 |

## Overview

Rebuilds, from the checkpoint alone, the genome of a saved individual for the plots: a `MultiDiGraph` that holds only the `_type` of each node (`MACRO` or `FRAME`, from the description of the grammar) and of each edge (`FRAMEWORK` for the children, in order; `LINK` for the references, those that are the form of an alternative of parameters included, see [`_current_form`](_current_form.md)). It also returns the color of each node (each element of the grammar gets its own) and the text of the macros ([`_macro_text`](_macro_text.md)). The nodes are numbered by `ids`, and node zero is a macro, as in an [`Individual`](../classes/individual/Individual.md). Used by `_draw`.

## Pseudocode

```text
elements ← the grammar of the checkpoint                                            # [1]
for node ∈ saved nodes:                                                             # [2]
    macro ← node zero ∨ its element is a macro                                      # [2]
    add the node with its type; its color is the index of its element              # [3]
    if macro and not zero: texts[n] ← _macro_text(...)                              # [4]
for node ∈ saved nodes:                                                             # [5]
    FRAMEWORK edge to each child; LINK edge to the target of each reference         # [5]
return G, colors, texts                                                             # [6]
```

## Implementation

```python
def _genome(
    data: dict, individual: dict, ids: dict[int, int]
) -> tuple[nx.MultiDiGraph, dict[int, int], dict[int, str]]:
    # [step 1]
    elements = data['grammar']['elements']
    G = nx.MultiDiGraph()
    colors: dict[int, int] = dict()
    known: dict[int | str, int] = dict()
    texts: dict[int, str] = dict()
    for node in individual['nodes']:
        element, n = node['element'], ids[node['id']]
        # [step 2]
        # node zero, the root, is a macro as in an Individual
        macro = element == 'zero' or elements[element]['kind'] == 'macro'
        # [step 3]
        G.add_node(n, _type=MACRO if macro else FRAME)
        colors[n] = known.setdefault(element, len(known))
        # [step 4]
        if macro and element != 'zero':
            texts[n] = _macro_text(elements, node, ids)
    # [step 5]
    for node in individual['nodes']:
        for child in node['children']:
            G.add_edge(ids[node['id']], ids[child], _type=FRAMEWORK)
        for parameter in node.get('parameters', dict()).values():
            _, parameter = _current_form(elements, None, parameter)
            if parameter.get('target') is not None:
                G.add_edge(ids[node['id']], ids[parameter['target']], _type=LINK)
    # [step 6]
    return G, colors, texts
```
