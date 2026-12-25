# forest_figure

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/_individual_as.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/_individual_as.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 17:14:01 |

## Overview

Draws a genome as a forest with its references and returns the matplotlib figure. It needs only the `_type` of nodes (`MACRO` or `FRAME`) and edges (`SYNTAX` or `LINK`), so a genome read from a checkpoint can be drawn without its grammar (see `byron.cli`).

Each depth of the syntactic tree is a row, and siblings and trees are drawn left to right in the order of the phenotype. Macros are circles and frames are squares, colored by the index in `colors`: a macro has the same color as in [`lgp_figure`](lgp_figure.md). Structure edges are solid gray; references between nodes at the same depth are drawn as arcs, the others as straight arrows, each in the color of its source or, for the further references of a node, with its hue swept by 30° each time (see [`_link_colors`](_link_colors.md)). All the arrows end at the border of their nodes, and are drawn over the nodes and under the labels. Frames are labeled with their number; macros with the first line of their entry in `texts` (see [`_text_labels`](_text_labels.md)), or with their number if `texts` is `None`. Fails an assertion if matplotlib is not installed.

## Pseudocode

```text
assert matplotlib is available                              # [1]
T ← copy of the syntactic tree; depth(n) ← |path(0, n)|     # [2]
size of the figure ← f(zoom, height, number of macros)      # [3]
layers[d] ← list of the n ≠ 0 at depth d, in preorder       # [4]
T ← T − {0}; pos ← multipartite_layout(T, layers)          # [4]
patch_pos(structure, pos)                                   # [4]
draw structure edges, macros, frames                        # [5]
labels ← numbers; on macros, their text if texts ≠ ∅        # [5]
links ← LINK edges u ≠ v, without repetitions               # [6]
color[e] ← _link_colors(links, colors of the nodes)         # [6]
draw links within a depth curved, the others straight       # [7]
draw all arrows over the nodes, under the labels            # [8]
return fig                                                  # [9]
```

## Implementation

```python
def forest_figure(G, colors, zoom=1.0, texts=None):
    # [step 1]
    assert matplotlib_available, (...)

    # [step 2]
    # depth of every node in the syntactic tree
    structure = get_syntactic_tree(G)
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
    # lists, in preorder: a layer given by attribute name would be a set
    layers = dict()
    for n in nx.dfs_preorder_nodes(structure, NODE_ZERO):
        if n != NODE_ZERO:
            layers.setdefault(T.nodes[n]["depth"], list()).append(n)
    pos = nx.multipartite_layout(T, subset_key=layers, align="horizontal")
    patch_pos(structure, pos)

    # [step 5]
    # structure edges, then macros (circles) and frames (squares)
    nx.draw_networkx_edges(T, pos, node_size=800, ax=ax, **GRAY_STYLE)
    nodelist = list(select_nodes(G, kind=MACRO, order='id'))
    nx.draw_networkx_nodes(T, pos, nodelist=nodelist, ..., cmap=plt.cm.tab20, vmin=0, vmax=19, ax=ax)
    nodelist = list(select_nodes(G, kind=FRAME, order='genome'))
    nx.draw_networkx_nodes(T, pos, nodelist=nodelist, node_shape="s", ..., cmap=plt.cm.Pastel1, vmin=0, vmax=8, ax=ax)
    # numbers on the frames; on the macros, their text if given
    labels = {n: n for n in T}
    if texts is not None:
        labels |= _text_labels(texts, select_nodes(G, kind=MACRO, order='id'))
    nx.draw_networkx_labels(T, pos, labels=labels, clip_on=False, ax=ax)

    # [step 6]
    links = list(dict.fromkeys((u, v) for u, v, k in G.edges(data='_type') if k == LINK and u != v))
    # the color of each node, as given by the color maps used above
    node_colors = {
        n: plt.cm.Pastel1(colors[n] / 8) if G.nodes[n]['_type'] == FRAME else plt.cm.tab20(colors[n] / 19) for n in T
    }
    link_colors = _link_colors(links, node_colors)

    # [step 7]
    # references within a depth are curved, the others straight
    for same_depth, style in ((True, "arc3,rad=-0.3"), (False, "arc3")):
        edges = [(u, v) for u, v in links if (T.nodes[u]["depth"] == T.nodes[v]["depth"]) == same_depth]
        nx.draw_networkx_edges(T, pos, edgelist=edges, edge_color=[link_colors[e] for e in edges], ..., **LINK_STYLE)

    # [step 8]
    for arrow in ax.patches:
        arrow.set_zorder(2.5)
    # nothing is cut at the border of the axes, which may cross the outer nodes
    for artist in (*ax.collections, *ax.patches):
        artist.set_clip_on(False)
    plt.box(False)
    # [step 9]
    return fig
```
