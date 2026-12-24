# lgp_figure

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/_individual_as.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/_individual_as.py) |
| **Code time** | 20-Dec-2026 23:57:49 |
| **Commit** | [`6ea3aff`](https://github.com/cad-polito-it/byron/commit/6ea3aff7242372915d8a1bc31a26844aa0c7c9cc) *refactor(classes): draw forests and LGP figures from a plain genome* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Draws the macros of a genome in columns, with the references, and returns the matplotlib figure. As for [`forest_figure`](forest_figure.md), the genome needs only the `_type` of nodes and edges; the text of each macro, written to its right (first line only, with `…` if there are more), is given apart in `texts`.

References within a column bulge to the left, away from the text; backward ones bulge further so as not to overlap a forward one between the same macros. Each reference has its own color. Fails an assertion if matplotlib is not installed.

## Pseudocode

```text
assert matplotlib is available                                  # [1]
columns, links ← _genome_lgp_columns(G)                         # [2]
pos[n] ← (column, −row)                                         # [3]
fig ← figure sized by zoom, columns, tallest column             # [4]
draw column chains, macros and their ids                        # [5]
draw first line of text(n) to the right of n                    # [6]
group links: across columns | forward | backward                # [7]
draw each group with its own curvature                          # [8]
return fig                                                      # [9]
```

## Implementation

```python
def lgp_figure(G, colors, texts, zoom=1.0):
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
    # the macros, chained in each column
    C = nx.DiGraph()
    C.add_nodes_from(pos)
    C.add_edges_from((a, b) for column in columns for a, b in zip(column, column[1:]))
    nx.draw_networkx_edges(C, pos, edge_color='lightgray', ...)
    nx.draw_networkx_nodes(C, pos, node_color=[colors[n] for n in C], cmap=plt.cm.tab20, ...)
    nx.draw_networkx_labels(C, pos, ax=ax)

    # [step 6]
    # the first line of the text of each macro, to its right
    labels = dict()
    for n in C:
        d = texts.get(n, '')
        labels[n] = '      ' + d.split('\n')[0].strip() + (' …' if '\n' in d else '')
    nx.draw_networkx_labels(C, pos, labels=labels, horizontalalignment='left', ax=ax)

    # [step 7]
    # one color per reference; three groups by curvature
    link_colors = {e: SHARP_COLORS_PALETTE[i % SHARP_COLORS_NUM] for i, e in enumerate(links)}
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
        nx.draw_networkx_edges(nx.DiGraph(edges), pos, edgelist=edges, connectionstyle=style, ...)

    plt.box(False)
    # [step 9]
    return fig
```
