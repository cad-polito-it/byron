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


# NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
from __future__ import annotations

__all__ = ['as_forest', 'as_lgp', 'forest_figure', 'lgp_figure']

import colorsys
from collections import Counter
from collections.abc import Iterable
from typing import Any

import networkx as nx

from byron.classes.node import NODE_ZERO
from byron.classes.node_reference import NodeReference
from byron.classes.node_view import NodeView
from byron.global_symbols import FRAME, LINK, MACRO, PARANOIA_SYSTEM_ERROR, matplotlib_available
from byron.tools.graph import _get_first_macro, get_node_color_dict, get_syntactic_tree
from byron.tools.selector import select_nodes

if matplotlib_available:
    import matplotlib.pyplot as plt


# how the gray arrows and the references are drawn, in all the figures; the
# gray ones are solid for the edges of the tree, dotted in the LGP, where they
# only show the order of the macros
GRAY_STYLE: dict[str, Any] = {
    'edge_color': 'lightgray',
    'arrowstyle': '-|>,head_length=.6,head_width=0.2',
}
LINK_STYLE: dict[str, Any] = {'width': 2.0, 'arrowstyle': '-|>,head_length=.7,head_width=0.3'}


def as_forest(self, filename: str | None = None, *, zoom: float = 1.0, numbers: bool = False, **kwargs: Any) -> None:
    r"""Draws the syntactic tree of the individual.

    Generate a figure representing the individual using NetworkX's
    `multipartite_layout` [1]_ with layers corresponding to the depth of nodes
    in the tree structure. Frames are labeled with their number, macros with
    the first line of their text. A reference has the color of its source.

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
    numbers: bool
        label the macros with their number instead of their text
    kwargs:
        optional arguments for pyplot's ``savefig``

    References
    ----------
    .. [1] https://networkx.org/documentation/stable/reference/generated/networkx.drawing.layout.multipartite_layout.html
    .. [2] https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.savefig.html

    """

    if filename:
        fig = self.canonic_representation._draw_forest(zoom, numbers)
        fig.savefig(filename, bbox_inches='tight', **kwargs)
        plt.close()
    else:
        self.canonic_representation._draw_forest(zoom, numbers)


def as_lgp(self, filename: str | None = None, *, zoom: float = 1.0, numbers: bool = False, **kwargs: Any) -> None:
    r"""Draws the individual as an LGP genome.

    Generates a figure with one column of macros for each tree hung from
    `NODE_ZERO`, resembling an individual in a Linear Genetic Programming [1]_
    system. In each column the macros follow the order of the phenotype,
    chained by dotted light-gray arrows; references (`LINK` edges) are drawn as
    arrows in the color of their source, and a reference to a frame points to
    its first macro. Each macro is labeled with the first line of its text.

    If `filename` is not None, instead of displaying it, the figure is saved
    using pyplot's savefig [2]_. The format is chosen by the extension.

    Parameters
    ----------
    filename: str
        name of the file (format based on extension)
    zoom: float
        scale factor of the figure
    numbers: bool
        label the macros with their number instead of their text
    kwargs:
        optional arguments for pyplot's ``savefig``

    References
    ----------
    .. [1] https://en.wikipedia.org/wiki/Linear_genetic_programming
    .. [2] https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.savefig.html

    """

    if filename:
        fig = self.canonic_representation._draw_lgp(zoom, numbers)
        fig.savefig(filename, bbox_inches='tight', **kwargs)
        plt.close()
    else:
        self.canonic_representation._draw_lgp(zoom, numbers)


def _macro_texts(individual: Any) -> dict[int, str]:  # (Any: an Individual)
    """Returns the text of each macro of an individual, by node."""
    # NOTE[GX]: number the counters of the genome, as in the phenotype
    # (26-dec-2026)
    individual.create_phenotype(real_nodes=True)
    return {
        n: NodeView(NodeReference(individual.genome, n)).safe_dump
        for n in select_nodes(individual.G, kind=MACRO, include_zero=True, order='genome')
    }


def _text_labels(texts: dict[int, str], macros: Iterable[int]) -> dict[int, str]:
    """Returns the labels of the macros: the first line of their texts."""
    labels = dict()
    for n in macros:
        first, more, _ = texts.get(n, '').partition('\n')
        # escaped, as matplotlib reads what is between two dollars as math
        labels[n] = (first.strip() + (' …' if more else '')).replace('$', r'\$')
    return labels


def _draw_forest(self, zoom: float, numbers: bool = False) -> Any:  # (Any: a matplotlib Figure)
    """Draws the individual using multipartite_layout."""
    assert nx.is_arborescence(self.syntactic_tree), f"{PARANOIA_SYSTEM_ERROR}: Syntactic tree is not a tree!?"
    texts = None if numbers else _macro_texts(self)
    return forest_figure(self.G, get_node_color_dict(self.G), zoom, texts)


def forest_figure(
    G: nx.MultiDiGraph, colors: dict[int, int], zoom: float = 1.0, texts: dict[int, str] | None = None
) -> Any:  # (Any: a Figure)
    """Draws a genome as a forest, with its references.

    The genome needs only the `_type` of its nodes (`MACRO` or `FRAME`) and
    of its edges (`SYNTAX` or `LINK`), so a genome read from a checkpoint
    can be drawn without its grammar (see `byron.cli`).

    Parameters
    ----------
    G
        The genome, with `NODE_ZERO` as root.
    colors
        The index of the color of each node, e.g. by the class of its element.
    zoom
        The scale factor of the figure.
    texts
        The text of each macro, whose first line is its label; with None, the
        macros are labeled with their number, as the frames.

    Returns
    -------
    Figure
        The matplotlib figure.
    """
    # NOTE[GX]: split from _draw_forest, to draw a genome read from a
    # checkpoint (20-dec-2026)
    assert matplotlib_available, (
        f"{PARANOIA_SYSTEM_ERROR}: plotting of individuals is not available: expected matplotlib — install it"
    )

    structure = get_syntactic_tree(G)
    T = structure.copy()

    for n in T:
        T.nodes[n]["depth"] = len(nx.shortest_path(T, 0, n))
    height = max(T.nodes[n]["depth"] for n in T.nodes)
    width = sum(1 for _ in select_nodes(G, kind=MACRO, include_zero=True))
    fig = plt.figure(figsize=(10 + zoom * width * 0.8, zoom * height + width / 2))
    ax = fig.add_subplot()

    T.remove_node(0)
    # NOTE[GX]: fix, a layer given by the name of an attribute becomes a set,
    # so siblings and trees were drawn in any order; give each layer as a list,
    # in the order of the phenotype (25-dec-2026)
    layers: dict[int, list[int]] = dict()
    for n in nx.dfs_preorder_nodes(structure, NODE_ZERO):
        if n != NODE_ZERO:
            layers.setdefault(T.nodes[n]["depth"], list()).append(n)
    pos = nx.multipartite_layout(T, subset_key=layers, align="horizontal")
    patch_pos(structure, pos)

    # draw structure
    # NOTE[GX]: give the size of the nodes to all edges: with the default one
    # the arrowheads ended inside the nodes (25-dec-2026)
    nx.draw_networkx_edges(T, pos, node_size=800, ax=ax, **GRAY_STYLE)
    # draw macros
    nodelist = list(select_nodes(G, kind=MACRO, order='id'))
    # NOTE[GX]: fix the range of the color maps, as in the LGP: it was that of
    # the values, so a macro had different colors in the two (25-dec-2026)
    nx.draw_networkx_nodes(
        T,
        pos,
        nodelist=nodelist,
        node_color=[colors[n] for n in nodelist],
        node_size=800,
        cmap=plt.cm.tab20,
        vmin=0,
        vmax=19,
        ax=ax,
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
        vmin=0,
        vmax=8,
        ax=ax,
    )
    # numbers on the frames; on the macros, their text if given
    labels = {n: n for n in T}
    if texts is not None:
        labels |= _text_labels(texts, select_nodes(G, kind=MACRO, order='id'))
    nx.draw_networkx_labels(T, pos, labels=labels, clip_on=False, ax=ax)

    ##########################################################################
    # Draw links
    links = list(dict.fromkeys((u, v) for u, v, k in G.edges(data='_type') if k == LINK and u != v))
    # the color of each node, as given by the color maps used above
    node_colors = {
        n: plt.cm.Pastel1(colors[n] / 8) if G.nodes[n]['_type'] == FRAME else plt.cm.tab20(colors[n] / 19) for n in T
    }
    link_colors = _link_colors(links, node_colors)
    # references within a depth are curved, the others straight
    for same_depth, style in ((True, "arc3,rad=-0.3"), (False, "arc3")):
        edges = [(u, v) for u, v in links if (T.nodes[u]["depth"] == T.nodes[v]["depth"]) == same_depth]
        nx.draw_networkx_edges(
            T,
            pos,
            edgelist=edges,
            edge_color=[link_colors[e] for e in edges],
            node_size=800,
            connectionstyle=style,
            ax=ax,
            **LINK_STYLE,
        )

    # all arrows over the nodes (zorder 2), and under the texts (zorder 3)
    for arrow in ax.patches:
        arrow.set_zorder(2.5)
    # nothing is cut at the border of the axes, which may cross the outer nodes
    for artist in (*ax.collections, *ax.patches):
        artist.set_clip_on(False)
    # plt.title(f'{self}')
    plt.box(False)

    return fig


def _link_colors(links: list[tuple[int, int]], node_colors: dict[int, tuple]) -> dict[tuple[int, int], tuple]:
    """Returns the color of each reference, from that of its source.

    The first reference of a node has the color of the node, each further one
    a hue 30° ahead of the previous.
    """
    drawn: Counter[int] = Counter()
    link_colors = dict()
    for u, v in links:
        hue, saturation, value = colorsys.rgb_to_hsv(*node_colors[u][:3])
        # the hue is a fraction of the circle: 30° are a twelfth of it
        link_colors[u, v] = colorsys.hsv_to_rgb((hue + drawn[u] / 12) % 1.0, saturation, value)
        drawn[u] += 1
    return link_colors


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

    T = get_syntactic_tree(G)

    # one column per child of NODE_ZERO, in the order of the children
    columns = [list(select_nodes(G, kind=MACRO, within=head)) for _, head in T.edges(NODE_ZERO)]
    columns = [c for c in columns if c]

    # dict.fromkeys drops the repetitions and keeps the order
    links = dict.fromkeys((u, _get_first_macro(v, G)) for u, v, k in G.edges(data='_type') if k == LINK)
    return columns, [(u, v) for u, v in links if v is not None and u != v]


def _draw_lgp(self, zoom: float, numbers: bool = False) -> Any:  # (Any: a matplotlib Figure)
    """Draws the macros of the individual in columns, with references."""
    texts = None if numbers else _macro_texts(self)
    return lgp_figure(self.G, get_node_color_dict(self.G), texts, zoom)


def lgp_figure(
    G: nx.MultiDiGraph, colors: dict[int, int], texts: dict[int, str] | None = None, zoom: float = 1.0
) -> Any:  # (Any: a Figure)
    """Draws the macros of a genome in columns, with references.

    The genome needs only the `_type` of its nodes and edges, as for
    `forest_figure`; the text of each macro, centered on its node, is given
    apart.

    Parameters
    ----------
    G
        The genome, with `NODE_ZERO` as root.
    colors
        The index of the color of each node, e.g. by the class of its element.
    texts
        The text of each macro, whose first line is its label; with None, the
        macros are labeled with their number.
    zoom
        The scale factor of the figure.

    Returns
    -------
    Figure
        The matplotlib figure.
    """
    # NOTE[GX]: split from _draw_lgp, to draw a genome read from a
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

    # the macros, chained in each column in the order of the phenotype: these
    # arrows are not edges of the genome
    C = nx.DiGraph()
    C.add_nodes_from(pos)
    C.add_edges_from((a, b) for column in columns for a, b in zip(column, column[1:]))
    nx.draw_networkx_edges(C, pos, style=':', node_size=600, ax=ax, **GRAY_STYLE)
    nx.draw_networkx_nodes(
        C, pos, node_color=[colors[n] for n in C], cmap=plt.cm.tab20, vmin=0, vmax=19, node_size=600, ax=ax
    )

    # labels centered on the nodes; not clipped, as long ones stick out
    labels = {n: n for n in C} if texts is None else _text_labels(texts, C)
    nx.draw_networkx_labels(C, pos, labels=labels, clip_on=False, ax=ax)

    # the references, in the colors of their sources: those within a column
    # bulge to the left, so the sign of the curvature follows the direction of
    # the arrow; backward ones bulge further, not to overlap a forward one
    # between the same macros
    link_colors = _link_colors(links, {n: plt.cm.tab20(colors[n] / 19) for n in C})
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
            node_size=600,
            connectionstyle=style,
            ax=ax,
            **LINK_STYLE,
        )

    # all arrows over the nodes (zorder 2), and under the texts (zorder 3)
    for arrow in ax.patches:
        arrow.set_zorder(2.5)
    # nothing is cut at the border of the axes, which may cross the outer nodes
    for artist in (*ax.collections, *ax.patches):
        artist.set_clip_on(False)
    plt.box(False)

    return fig


def patch_pos(
    G: nx.DiGraph,
    pos: dict,
) -> None:
    """Flips the layout so that the tree grows rightward and downward."""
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
