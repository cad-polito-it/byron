# lgp_figure

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/_individual_as.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/_individual_as.py) |
| **Code time** | 20-Dec-2026 23:57:49 |
| **Commit** | [`6ea3aff`](https://github.com/cad-polito-it/byron/commit/6ea3aff7242372915d8a1bc31a26844aa0c7c9cc) *refactor(classes): draw forests and LGP figures from a plain genome (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 16:57:59 |

## Overview

Draws the macros of a genome in columns, with the references, and returns the matplotlib figure. As for [`forest_figure`](forest_figure.md), the genome needs only the `_type` of nodes and edges; the text of each macro, centered on its node (first line only, see [`_text_labels`](_text_labels.md)), is given apart in `texts`; with `None`, the macros are labeled with their number.

The macros of a column are chained by dotted gray arrows, which only show their order and are not edges of the genome. All the arrows are drawn over the nodes and under the texts. References within a column bulge to the left; backward ones bulge further so as not to overlap a forward one between the same macros. A reference has the color of its source or, for the further references of a node, with its hue swept by 30° each time (see [`_link_colors`](_link_colors.md)). Fails an assertion if matplotlib is not installed.

## Pseudocode

```text
assert matplotlib is available                                  # [1]
columns, links ← _genome_lgp_columns(G)                         # [2]
pos[n] ← (column, −row)                                         # [3]
fig ← figure sized by zoom, columns, tallest column             # [4]
draw column chains and macros                                   # [5]
label(n) ← first line of text(n), or n if texts = ∅             # [6]
group links: across columns | forward | backward                # [7]
draw each group with its own curvature                          # [8]
draw all arrows over the nodes, under the texts                 # [9]
return fig                                                      # [10]
```

## Implementation

```python
def lgp_figure(G, colors, texts=None, zoom=1.0):
    # [step 1]
    assert matplotlib_available, (...)

    # [step 2]
    columns, links = _genome_lgp_columns(G)

    # [step 3]
    # columns left to right, macros top to bottom
    pos = {n: (float(c), -float(r)) for c, column in enumerate(columns) for r, n in enumerate(column)}
    column_of = {n: c for c, column in enumerate(columns) for n in column}

    # [step 4]
    fig = plt.figure(figsize=(7 + 5 * zoom + zoom * len(columns) * 2.0,
                              2 + zoom * max((len(c) for c in columns), default=1) * 0.8))
    ax = fig.add_subplot()

    # [step 5]
    # the macros, chained in each column: not edges of the genome
    C = nx.DiGraph()
    C.add_nodes_from(pos)
    C.add_edges_from((a, b) for column in columns for a, b in zip(column, column[1:]))
    nx.draw_networkx_edges(C, pos, style=':', node_size=600, ax=ax, **GRAY_STYLE)
    nx.draw_networkx_nodes(C, pos, node_color=[colors[n] for n in C], cmap=plt.cm.tab20, ...)

    # [step 6]
    # labels centered on the nodes; not clipped, as long ones stick out
    labels = {n: n for n in C} if texts is None else _text_labels(texts, C)
    nx.draw_networkx_labels(C, pos, labels=labels, clip_on=False, ax=ax)

    # [step 7]
    # the colors of the sources; three groups by curvature
    link_colors = _link_colors(links, {n: plt.cm.tab20(colors[n] / 19) for n in C})
    forward, backward, across = 'arc3,rad=0.3', 'arc3,rad=-0.6', 'arc3,rad=-0.1'
    groups = {forward: [], backward: [], across: []}
    for u, v in links:
        if column_of[u] != column_of[v]:
            groups[across].append((u, v))
        elif pos[v][1] < pos[u][1]:
            groups[forward].append((u, v))
        else:
            groups[backward].append((u, v))
    # [step 8]
    for style, edges in groups.items():
        if not edges:
            continue
        nx.draw_networkx_edges(nx.DiGraph(edges), pos, edgelist=edges, connectionstyle=style, ..., **LINK_STYLE)

    # [step 9]
    for arrow in ax.patches:
        arrow.set_zorder(2.5)
    # nothing is cut at the border of the axes, which may cross the outer nodes
    for artist in (*ax.collections, *ax.patches):
        artist.set_clip_on(False)
    plt.box(False)
    # [step 10]
    return fig
```
