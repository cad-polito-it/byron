# _canonic_ids

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 20-Dec-2026 23:57:50 |
| **Commit** | [`d4a1383`](https://github.com/cad-polito-it/byron/commit/d4a13833d97a77b587bd03c1beca39881e57b571) *feat(cli)!: export sources, forests or LGP figures with -f, normalizing ids* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Returns the canonic id of each node of a saved individual, as [`Node.relabel_to_canonic_form`](../classes/node/Node.md) numbers them: in the depth-first preorder of the structure from node zero, i.e., in the order of the phenotype, then the nodes it does not reach, in the order of the genome. Used by [`export`](export.md) to number the nodes as in the phenotype (`--normalize`).

## Pseudocode

```text
children ← {id: children} of the saved nodes                                      # [1]
order ← []; stack ← [0] if node zero is saved                                      # [2]
while stack ≠ ∅: node ← pop; order += node; push its children reversed            # [3]
add the nodes not reached, in the order of the genome                              # [4]
return {old: new} where new is the position in order                               # [5]
```

## Implementation

```python
def _canonic_ids(individual: dict) -> dict[int, int]:
    # [step 1]
    children = {n['id']: n['children'] for n in individual['nodes']}
    # [step 2]
    order: list[int] = list()
    stack = [0] if 0 in children else []
    # [step 3]
    # reversed, so that the first child is visited first
    while stack:
        node = stack.pop()
        order.append(node)
        stack.extend(reversed(children[node]))
    # [step 4]
    reached = set(order)
    order += [n['id'] for n in individual['nodes'] if n['id'] not in reached]
    # [step 5]
    return {old: new for new, old in enumerate(order)}
```
