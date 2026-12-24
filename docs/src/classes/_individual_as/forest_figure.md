# forest_figure

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/_individual_as.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/_individual_as.py) |
| **Code time** | 21-Dec-2026 12:17:15 |
| **Commit** | [`8394282`](https://github.com/cad-polito-it/byron/commit/8394282835a1ac6dddeb7626d975030927ea4dd5) *feat(tools)!: add a generic selector of genome nodes* |
| **Doc time** | 24-Dec-2026 12:56:45 |

## Overview

Draws a genome as a forest with its references and returns the matplotlib figure. It needs only the `_type` of nodes (`MACRO` or `FRAME`) and edges (`FRAMEWORK` or `LINK`), so a genome read from a checkpoint can be drawn without its grammar (see `byron.cli`).

Macros are circles and frames are squares, colored by the index in `colors`. Structure edges are dotted gray; references between nodes at the same depth are drawn as arcs, the others as straight arrows, each in its own color. Fails an assertion if matplotlib is not installed.

## Pseudocode

```text
assert matplotlib is available                              # [1]
T ← copy of the structure tree; depth(n) ← |path(0, n)|     # [2]
size of the figure ← f(zoom, height, number of macros)      # [3]
T ← T − {0}; pos ← multipartite_layout(T, by depth)         # [4]
patch_pos(structure, pos)                                   # [4]
draw structure edges, macros, frames, labels                # [5]
draw LINK edges u ≠ v within a depth (curved)               # [6]
draw LINK edges across depths (straight)                    # [7]
return fig                                                  # [8]
```

## Implementation

```python
def forest_figure(G, colors, zoom=1.0):
    # [step 1]
    assert matplotlib_available, (...)

    # [step 2]
    # depth of every node in the structure tree
    structure = get_structure(G)
    T = structure.copy()
    for n in T:
        T.nodes[n]["depth"] = len(nx.shortest_path(T, 0, n))
    height = max(T.nodes[n]["depth"] for n in T.nodes)
    width = sum(1 for _ in select_nodes(G, kind=MACRO, include_zero=True))
    # [step 3]
    fig = plt.figure(figsize=(10 + zoom * width * 0.8, zoom * height + width / 2))
    ax = fig.add_subplot()

    # [step 4]
    # NODE_ZERO is not drawn; patch_pos fixes the orientation
    T.remove_node(0)
    pos = nx.multipartite_layout(T, subset_key="depth", align="horizontal")
    patch_pos(structure, pos)

    # [step 5]
    # structure edges, then macros (circles), frames (squares), labels
    nx.draw_networkx_edges(T, pos, style=":", edge_color="lightgray", ...)
    nodelist = list(select_nodes(G, kind=MACRO, order='id'))
    nx.draw_networkx_nodes(T, pos, nodelist=nodelist, ..., cmap=plt.cm.tab20, ax=ax)
    nodelist = list(select_nodes(G, kind=FRAME, order='genome'))
    nx.draw_networkx_nodes(T, pos, nodelist=nodelist, node_shape="s", ..., cmap=plt.cm.Pastel1, ax=ax)
    nx.draw_networkx_labels(T, pos)

    # [step 6]
    # references within a depth: curved arrows
    T.remove_edges_from(tuple(T.edges))
    T.add_edges_from(
        (u, v) for u, v, k in G.edges(data='_type')
        if u != v and k == LINK and T.nodes[u]["depth"] == T.nodes[v]["depth"]
    )
    nx.draw_networkx_edges(T, pos, edge_color=[...], connectionstyle="arc3,rad=-0.3", ...)

    # [step 7]
    # references across depths: straight arrows
    T.remove_edges_from(tuple(T.edges))
    T.add_edges_from(
        (u, v) for u, v, k in G.edges(data='_type') if k == LINK and T.nodes[u]["depth"] != T.nodes[v]["depth"]
    )
    nx.draw_networkx_edges(T, pos, edge_color=[...], ...)

    plt.box(False)
    # [step 8]
    return fig
```
