###################################|###|####################################
#   _____                          |   |                                   #
#  |  __ \--.--.----.-----.-----.  |===|  This file is part of Byron, an   #
#  |  __ <  |  |   _|  _  |     |  |___|  evolutionary source-code fuzzer. #
#  |____/ ___  |__| |_____|__|__|   ).(   Version 0.8a2 "Don Juan"         #
#        |_____|                    \|/                                    #
#################################### ' #####################################

# Copyright 2023-26 Giovanni Squillero and Alberto Tonda
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at:
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
# WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
#
# See the License for the specific language governing permissions and
# limitations under the License.

# =[ HISTORY ]===============================================================
# v1 / August 2023 / Squillero (GX)
# v1.1 / December 2026 / Claude Code (CC)

# NOTE[GX]: This file contains code that some programmer may find upsetting


__all__ = ['as_forest', 'as_lgp', 'forest_figure', 'lgp_figure']

from typing import Any

import networkx as nx

from byron.classes.node import NODE_ZERO
from byron.classes.node_reference import NodeReference
from byron.classes.node_view import NodeView
from byron.global_symbols import *
from byron.global_symbols import PARANOIA_SYSTEM_ERROR
from byron.tools.graph import *
from byron.tools.selector import select_nodes

if matplotlib_available:
    import matplotlib.pyplot as plt

# A rainbow color mapping using matplotlib's tableau colors
SHARP_COLORS_NUM = 7
SHARP_COLORS_PALETTE = [
    "tab:blue",  # 1f77b4
    "tab:orange",  # ff7f0e
    "tab:green",  # 2ca02c
    "tab:red",  # d62728
    "tab:purple",  # 9467bd
    # 'tab:brown',  # 8c564b
    # 'tab:pink',  # e377c2
    # 'tab:gray',  # 7f7f7f
    "tab:olive",  # bcbd22
    "tab:cyan",  # 17becf
]


def as_forest(self, filename: str | None = None, *, zoom: float = 1.0, **kwargs) -> None:
    r"""Draws the structure tree of the individual.

    Generate a figure representing the individual using NetworkX's
    `multipartite_layout` [1]_ with layers corresponding to the depth of nodes
    in the tree structure.

    The `figsize` argument is forwarded to pyplot's `figure`.

    If `filename` is not None, instead of displaying it, the figure is saved
    using pyplot's savefig [2]_. The format is chosen by the extension.

    Possible `kwargs`, are passed to pyplot's ``savefig``.

    Notes
    -----
        Consider using ``bbox_inches='tight'`` to trim the empty border.

    Parameters
    ----------
    figsize: tuple
        pyplot's ``figsize`` in inches
    filename: str
        name of the file (format based on extension)
    kwargs:
        optional arguments for pyplot's ``savefig``

    References
    ----------
    .. [1] https://networkx.org/documentation/stable/reference/generated/networkx.drawing.layout.multipartite_layout.html
    .. [2] https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.savefig.html

    """

    if filename:
        fig = self.canonic_representation._draw_forest(zoom)
        fig.savefig(filename, bbox_inches='tight', **kwargs)
        plt.close()
    else:
        self.canonic_representation._draw_forest(zoom)


def as_lgp(self, filename: str | None = None, *, zoom: float = 1.0, **kwargs) -> None:
    r"""Draws the individual as an LGP genome.

    Generates a figure with one column of macros for each tree hung from
    `NODE_ZERO`, resembling an individual in a Linear Genetic Programming [1]_
    framework. In each column the macros follow the order of the phenotype,
    chained by light-gray arrows; references (`LINK` edges) are drawn as
    colored arrows, and a reference to a frame points to its first macro.

    If `filename` is not None, instead of displaying it, the figure is saved
    using pyplot's savefig [2]_. The format is chosen by the extension.

    Parameters
    ----------
    filename: str
        name of the file (format based on extension)
    zoom: float
        scale factor of the figure
    kwargs:
        optional arguments for pyplot's ``savefig``

    References
    ----------
    .. [1] https://en.wikipedia.org/wiki/Linear_genetic_programming
    .. [2] https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.savefig.html

    """

    if filename:
        fig = self.canonic_representation._draw_lgp(zoom)
        fig.savefig(filename, bbox_inches='tight', **kwargs)
        plt.close()
    else:
        self.canonic_representation._draw_lgp(zoom)


def _draw_forest(self, zoom: float) -> Any:  # (Any: a matplotlib Figure)
    """Draws the individual using multipartite_layout."""
    assert nx.is_arborescence(self.structure_tree), f"{PARANOIA_SYSTEM_ERROR}: Structure tree is not a tree!?"
    return forest_figure(self.G, get_node_color_dict(self.G), zoom)


def forest_figure(G: nx.MultiDiGraph, colors: dict[int, int], zoom: float = 1.0) -> Any:  # (Any: a Figure)
    """Draws a genome as a forest, with its references.

    The genome needs only the `_type` of its nodes (`MACRO` or `FRAME`) and
    of its edges (`FRAMEWORK` or `LINK`), so a genome read from a checkpoint
    can be drawn without its grammar (see `byron.cli`).

    Parameters
    ----------
    G
        The genome, with `NODE_ZERO` as root.
    colors
        The index of the color of each node, e.g. by the class of its element.
    zoom
        The scale factor of the figure.

    Returns
    -------
    Figure
        The matplotlib figure.
    """
    # NOTE[CC]: split from _draw_forest, to draw a genome read from a
    # checkpoint (20-dec-2026)
    assert matplotlib_available, (
        f"{PARANOIA_SYSTEM_ERROR}: plotting of individuals is not available: expected matplotlib — install it"
    )

    structure = get_structure(G)
    T = structure.copy()

    for n in T:
        T.nodes[n]["depth"] = len(nx.shortest_path(T, 0, n))
    height = max(T.nodes[n]["depth"] for n in T.nodes)
    width = sum(1 for _ in select_nodes(G, kind=MACRO, include_zero=True))
    fig = plt.figure(figsize=(10 + zoom * width * 0.8, zoom * height + width / 2))
    ax = fig.add_subplot()

    T.remove_node(0)
    pos = nx.multipartite_layout(T, subset_key="depth", align="horizontal")
    patch_pos(structure, pos)

    # draw structure
    nx.draw_networkx_edges(
        T, pos, style=":", edge_color="lightgray", arrowstyle="-|>,head_length=.6,head_width=0.2", ax=ax
    )
    # draw macros
    nodelist = list(select_nodes(G, kind=MACRO, order='id'))
    nx.draw_networkx_nodes(
        T, pos, nodelist=nodelist, node_color=[colors[n] for n in nodelist], node_size=800, cmap=plt.cm.tab20, ax=ax
    )
    # draw frames
    nodelist = list(select_nodes(G, kind=FRAME, order='genome'))
    nx.draw_networkx_nodes(
        T,
        pos,
        nodelist=nodelist,
        node_shape="s",
        node_size=800,
        node_color=[colors[n] for n in nodelist],
        cmap=plt.cm.Pastel1,
        ax=ax,
    )
    nx.draw_networkx_labels(T, pos)

    ##############################################################################
    # Draw links
    T.remove_edges_from(tuple(T.edges))
    T.add_edges_from(
        (u, v)
        for u, v, k in G.edges(data='_type')
        if u != v and k == LINK and T.nodes[u]["depth"] == T.nodes[v]["depth"]
    )
    nx.draw_networkx_edges(
        T,
        pos,
        edge_color=[SHARP_COLORS_PALETTE[n % SHARP_COLORS_NUM] for n in range(T.number_of_edges())],
        connectionstyle="arc3,rad=-0.3",
        arrowstyle="-|>,head_length=1,head_width=0.6",
        ax=ax,
    )

    T.remove_edges_from(tuple(T.edges))
    T.add_edges_from(
        (u, v) for u, v, k in G.edges(data='_type') if k == LINK and T.nodes[u]["depth"] != T.nodes[v]["depth"]
    )
    nx.draw_networkx_edges(
        T,
        pos,
        edge_color=[SHARP_COLORS_PALETTE[n % SHARP_COLORS_NUM] for n in range(T.number_of_edges())],
        arrowstyle="-|>,head_length=1,head_width=0.6",
        ax=ax,
    )

    # plt.title(f'{self}')
    plt.box(False)

    return fig


def _lgp_columns(self) -> tuple[list[list[int]], list[tuple[int, int]]]:
    """Returns the columns of macros and the references drawn by `as_lgp`."""
    return _genome_lgp_columns(self.G)


def _genome_lgp_columns(G: nx.MultiDiGraph) -> tuple[list[list[int]], list[tuple[int, int]]]:
    """Returns the columns of macros and the references of a genome.

    Each column lists the macros of a tree hung from `NODE_ZERO`, in
    depth-first preorder; trees without macros give no column. Each
    reference is a `(source, target)` pair of macros, in the order of the
    `LINK` edges of the genome, without repetitions: a reference to a frame
    is replaced by a reference to its first macro, and it is dropped if the
    frame has none, or if it would point to its own source.
    """

    T = get_structure(G)

    # one column per child of NODE_ZERO, in the order of the children
    columns = [list(select_nodes(G, kind=MACRO, within=head)) for _, head in T.edges(NODE_ZERO)]
    columns = [c for c in columns if c]

    # dict.fromkeys drops the repetitions and keeps the order
    links = dict.fromkeys((u, _get_first_macro(v, G)) for u, v, k in G.edges(data='_type') if k == LINK)
    return columns, [(u, v) for u, v in links if v is not None and u != v]


def _draw_lgp(self, zoom: float) -> Any:  # (Any: a matplotlib Figure)
    """Draws the macros of the individual in columns, with references."""
    texts = {
        n: NodeView(NodeReference(self.genome, n)).safe_dump
        for n in select_nodes(self.G, kind=MACRO, include_zero=True, order='genome')
    }
    return lgp_figure(self.G, get_node_color_dict(self.G), texts, zoom)


def lgp_figure(G: nx.MultiDiGraph, colors: dict[int, int], texts: dict[int, str], zoom: float = 1.0) -> Any:
    """Draws the macros of a genome in columns, with references.

    The genome needs only the `_type` of its nodes and edges, as for
    `forest_figure`; the text of each macro, written to its right, is given
    apart.

    Parameters
    ----------
    G
        The genome, with `NODE_ZERO` as root.
    colors
        The index of the color of each node, e.g. by the class of its element.
    texts
        The text of each macro; its first line is shown.
    zoom
        The scale factor of the figure.

    Returns
    -------
    Figure
        The matplotlib figure.
    """
    # NOTE[CC]: split from _draw_lgp, to draw a genome read from a
    # checkpoint (20-dec-2026)
    assert matplotlib_available, (
        f"{PARANOIA_SYSTEM_ERROR}: plotting of individuals is not available: expected matplotlib — install it"
    )

    columns, links = _genome_lgp_columns(G)

    # columns left to right, macros top to bottom
    pos = {n: (float(c), -float(r)) for c, column in enumerate(columns) for r, n in enumerate(column)}
    column_of = {n: c for c, column in enumerate(columns) for n in column}

    fig = plt.figure(
        figsize=(
            7 + 5 * zoom + zoom * len(columns) * 2.0,
            2 + zoom * max((len(c) for c in columns), default=1) * 0.8,
        )
    )
    ax = fig.add_subplot()

    # the macros, chained in each column by FRAMEWORK edges
    C = nx.DiGraph()
    C.add_nodes_from(pos)
    C.add_edges_from((a, b) for column in columns for a, b in zip(column, column[1:]))
    nx.draw_networkx_edges(
        C, pos, edge_color='lightgray', node_size=600, arrowstyle='-|>,head_length=.4,head_width=0.15', ax=ax
    )
    nx.draw_networkx_nodes(
        C, pos, node_color=[colors[n] for n in C], cmap=plt.cm.tab20, vmin=0, vmax=19, node_size=600, ax=ax
    )
    nx.draw_networkx_labels(C, pos, ax=ax)

    # the first line of the text of each macro, to its right
    labels = dict()
    for n in C:
        d = texts.get(n, '')
        labels[n] = '      ' + d.split('\n')[0].strip() + (' …' if '\n' in d else '')
    nx.draw_networkx_labels(C, pos, labels=labels, horizontalalignment='left', ax=ax)

    # the references, each in its own color: those within a column bulge to
    # the left, away from the text of the macros, so the sign of the curvature
    # follows the direction of the arrow; backward ones bulge further, not to
    # overlap a forward one between the same macros
    link_colors = {e: SHARP_COLORS_PALETTE[i % SHARP_COLORS_NUM] for i, e in enumerate(links)}
    forward, backward, across = 'arc3,rad=0.3', 'arc3,rad=-0.6', 'arc3,rad=-0.1'
    groups: dict[str, list[tuple[int, int]]] = {forward: list(), backward: list(), across: list()}
    for u, v in links:
        if column_of[u] != column_of[v]:
            groups[across].append((u, v))
        elif pos[v][1] < pos[u][1]:
            groups[forward].append((u, v))
        else:
            groups[backward].append((u, v))
    for style, edges in groups.items():
        if not edges:
            continue
        L = nx.DiGraph(edges)
        nx.draw_networkx_edges(
            L,
            pos,
            edgelist=edges,
            edge_color=[link_colors[e] for e in edges],
            width=2.0,
            alpha=0.7,
            node_size=600,
            connectionstyle=style,
            arrowstyle='-|>,head_length=.7,head_width=0.3',
            ax=ax,
        )

    plt.box(False)

    return fig


def patch_pos(
    G: nx.DiGraph,
    pos: dict,
) -> None:
    # NOTE[CC]: fix L16, each pair of branches repeated the same comparison, so
    # plots were always flipped vertically, never horizontally. The preorder
    # should read left to right and top to bottom: an axis is flipped if the
    # steps the other way prevail (17-dec-2026)
    pos_order = [n for n in list(nx.dfs_preorder_nodes(G, NODE_ZERO)) if n in pos]
    steps = list(zip(pos_order, pos_order[1:]))
    # int(): the layouts of networkx give NumPy arrays, whose booleans do not
    # subtract
    rightward = sum(int(pos[b][0] > pos[a][0]) - int(pos[b][0] < pos[a][0]) for a, b in steps)
    downward = sum(int(pos[b][1] < pos[a][1]) - int(pos[b][1] > pos[a][1]) for a, b in steps)
    if rightward < 0:
        for n in pos:
            pos[n][0] = -pos[n][0]
    if downward < 0:
        for n in pos:
            pos[n][1] = -pos[n][1]
