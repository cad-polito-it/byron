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
# v1.1 / August 2024 / Squillero (GX)
# v1.2 / December 2026 / Claude Code (CC)

# NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
from __future__ import annotations

__all__ = [
    'NodeContext',
    '_get_first_macro',
    'discard_useless_components',
    'fasten_subtree_parameters',
    'get_context',
    'get_node_color_dict',
    'get_node_parameters',
    'get_parent_frame_dictionary',
    'get_predecessor',
    'get_siblings',
    'get_syntactic_tree',
    'get_successors',
    'make_digraph_cached',
    'remove_nodes',
    'reorder',
    'set_successors_order',
]

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from functools import lru_cache

import networkx as nx

import byron.classes.node  # noqa: F401
from byron.classes.node import NODE_ZERO
from byron.classes.node_reference import NodeReference
from byron.classes.parameter import ParameterABC, ParameterSharedABC
from byron.global_symbols import LINK, MACRO, PARANOIA_SYSTEM_ERROR, PARANOIA_VALUE_ERROR, SYNTAX
from byron.tools.selector import select_nodes
from byron.user_messages import check_valid_type

# =[PUBLIC FUNCTIONS]==========================================================


def get_successors(ref: NodeReference) -> tuple[int]:
    """Returns the successors of a node along the syntax edges."""
    G = ref.graph
    return tuple(v for u, v, d in G.out_edges(ref.node, data='_type') if d == SYNTAX)


def get_predecessor(ref: NodeReference) -> int:
    """Returns the predecessor of a node along the syntax edges."""
    return next((u for u, v, k in ref.graph.in_edges(ref.node, data='_type') if k == SYNTAX), 0)


def get_siblings(ref: NodeReference) -> tuple[int]:
    """Returns all successors of the node's only predecessor.

    That is, the node itself and its siblings.

    Parameters
    ----------
    ref : NodeReference
        The node.

    Returns
    -------
    tuple[int]
        The node indexes.
    """

    assert ref.node != NODE_ZERO, f"{PARANOIA_VALUE_ERROR}: NODE_ZERO has no siblings"
    return get_successors(NodeReference(ref.graph, get_predecessor(ref)))


# NOTE[GX]: the neighborhood of a node, in the tree and in the graph
# (13-dec-2026)
@dataclass(frozen=True, slots=True)
class NodeContext:
    """The neighborhood of a node in the genome of an individual.

    The first three sets come from the syntactic tree (`SYNTAX` edges),
    the last two from the references (`LINK` edges). A node that references
    itself is in both `referenced` and `references`.

    Attributes
    ----------
    parents : frozenset[int]
        The ancestors of the node in the syntactic tree: its parent, the
        parent of its parent, and so on, up to `NODE_ZERO`.
    descendants : frozenset[int]
        All the nodes below the node in the syntactic tree.
    siblings : frozenset[int]
        The other children of the parent of the node, without the node.
    referenced : frozenset[int]
        The nodes that reference the node, i.e., whose structural
        parameters have it as target.
    references : frozenset[int]
        The nodes that the structural parameters of the node reference.
    """

    parents: frozenset[int]
    descendants: frozenset[int]
    siblings: frozenset[int]
    referenced: frozenset[int]
    references: frozenset[int]


def get_context(ref: NodeReference) -> NodeContext:
    """Returns the neighborhood of a node in the tree and in the graph.

    Parameters
    ----------
    ref : NodeReference
        The node.

    Returns
    -------
    NodeContext
        Its ancestors, descendants and siblings in the syntactic tree, and
        the nodes that reference it or that it references.
    """

    G = ref.graph
    T = get_syntactic_tree(G)
    if ref.node == NODE_ZERO:
        siblings = frozenset()
    else:
        siblings = frozenset(get_successors(NodeReference(G, get_predecessor(ref)))) - {ref.node}
    return NodeContext(
        parents=frozenset(nx.ancestors(T, ref.node)),
        descendants=frozenset(nx.descendants(T, ref.node)),
        siblings=siblings,
        referenced=frozenset(u for u, _, d in G.in_edges(ref.node, data='_type') if d == LINK),
        references=frozenset(v for _, v, d in G.out_edges(ref.node, data='_type') if d == LINK),
    )


def set_successors_order(ref: NodeReference, new_order: Sequence[int]) -> None:
    """Reorders the children of a node in the syntactic tree.

    The order of the `SYNTAX` edges in the adjacency of the genome is the
    order of the children everywhere: in the syntactic tree, in the dump, in
    clones and in checkpoints.

    Parameters
    ----------
    ref : NodeReference
        The node.
    new_order : Sequence[int]
        The current children of the node, in the new order.
    """
    assert check_valid_type(new_order, Sequence)
    G = ref.graph
    edges = list(G.out_edges(ref.node, keys=True, data=True))
    current = [v for _, v, k, d in edges if d['_type'] == SYNTAX]
    assert all(k == 0 for _, _, k, d in edges if d['_type'] == SYNTAX), (
        f"{PARANOIA_VALUE_ERROR}: Found a SYNTAX edge with key != 0"
    )
    assert sorted(current) == sorted(new_order), (
        f"{PARANOIA_VALUE_ERROR}: Mismatching new order: {current} vs. {new_order}."
    )

    # NOTE[GX]: remove and add back all the out-edges, the LINK ones too: a
    # target keeps its place in the adjacency while any edge to it is left,
    # so removing only the SYNTAX edges might not move it (18-dec-2026)
    attributes = {v: d for _, v, _, d in edges if d['_type'] == SYNTAX}
    G.remove_edges_from([(u, v, k) for u, v, k, _ in edges])
    G.add_edges_from((ref.node, v, 0, attributes[v]) for v in new_order)
    G.add_edges_from((u, v, k, d) for u, v, k, d in edges if d['_type'] != SYNTAX)


def reorder(G: nx.MultiDiGraph) -> None:
    """Sorts the children of every node of the syntactic tree by `_order`.

    Visits the syntactic tree from `NODE_ZERO` and, at every node with more
    than one child, sorts the children by the extra parameter `_order` of
    their own element (e.g. `byron.g.macro('nop', _order=1)`, or
    `byron.g.sequence([...], _order=1)` on a frame); the values inherited
    from the ancestors and the defaults are ignored. The sort is stable:
    children with an _order come first, in increasing _order;
    children without one come after; ties keep their current order.

    _order values are not checked: values that cannot be compared with each
    other, such as `'A'` and `(2, 3)`, make `sorted` raise `TypeError`.

    The genome is changed in place. Neither the order of the children of a
    `FrameSequence` nor the direction of local references is checked, so
    _order values on those elements can give individuals that the grammar
    would not generate.

    Parameters
    ----------
    G : nx.MultiDiGraph
        The genome of an individual.
    """
    # an explicit stack instead of recursion: deep trees do not hit the
    # recursion limit, and the order of the visit does not matter
    stack: list[int] = [NODE_ZERO]
    while stack:
        ref = NodeReference(G, stack.pop())
        children = get_successors(ref)
        if len(children) > 1:
            order_value = {c: G.nodes[c]['_selement'].EXTRA_PARAMETERS.get('_order') for c in children}
            # `sorted` is stable; `None` is kept out of the comparisons
            first = sorted((c for c in children if order_value[c] is not None), key=order_value.get)
            last = [c for c in children if order_value[c] is None]
            new_order = first + last
            if new_order != list(children):
                set_successors_order(ref, new_order)
        stack.extend(children)


def remove_nodes(G: nx.MultiDiGraph, nodes: Iterable[int]) -> None:
    """Removes nodes from a genome, and passes on the shared values they own.

    A removed node may hold the owner of a shared value, the only instance
    that can change it. After the removal, the owner gives the value to
    another instance left in the genome (`pass_ownership`); the check is done
    only for the owners among the removed nodes.

    Parameters
    ----------
    G : nx.MultiDiGraph
        The genome.
    nodes : Iterable[int]
        The nodes to remove; those not in the genome are ignored.
    """
    nodes = [n for n in nodes if n in G]
    owners = [p for n in nodes for p in G.nodes[n].values() if isinstance(p, ParameterSharedABC) and p.is_owner]
    G.remove_nodes_from(nodes)
    for owner in owners:
        owner.pass_ownership(G)


def get_node_color_dict(G: nx.MultiDiGraph) -> dict[int, int]:
    """Assigns each node an index based on the class of its element."""
    known_labels: dict[str, int] = dict()
    colors = dict()
    for n in G:
        # NOTE[GX]: key on the class id, the factories give the same name to
        # all their classes, so all macros had the same color (20-dec-2026)
        name = G.nodes[n]['_selement'].__class__.BYRON_CLASS_ID
        if name not in known_labels:
            known_labels[name] = len(known_labels)
        colors[n] = known_labels[name]
    return colors


def get_node_parameters(G: nx.classes.MultiDiGraph, root: int | None = None) -> list[tuple]:
    r"""Returns the parameters of all macro instances, as `(node, parameter)`.

    Parameters
    ----------
    G
        The MultiDiGraph with both the syntactic tree and the structural links
    root
        If specified, only the parameters of the subtree of `root`, in the
        preorder of the syntactic tree; otherwise, those of all the nodes,
        in the order of `G.nodes`.

    Returns
    -------
    list
        The pairs `(node, parameter)`, i.e., ``list[tuple[int,
        ParameterABC]]``.
    """

    if root is None:
        nodes = select_nodes(G, parameter=ParameterABC, include_zero=True, order='genome')
    else:
        nodes = select_nodes(G, parameter=ParameterABC, within=root, include_zero=True)
    return [(n, p) for n in nodes for p in G.nodes[n].values() if isinstance(p, ParameterABC)]


# =[PRIVATE FUNCTIONS]=========================================================


def _get_first_macro(root: int, G: nx.MultiDiGraph) -> int | None:
    """Returns the first macro of a subtree, in preorder, or None.

    Only the `_type` of the nodes is read, so it works on plain genomes.
    """
    return next(select_nodes(G, kind=MACRO, within=root, include_zero=True), None)


def fasten_subtree_parameters(node_reference: NodeReference) -> None:
    """Fastens the parameters of the subtree to their nodes.

    Only the structural parameters, and the alternatives that may take their
    form, keep the node.
    """
    for n, p in get_node_parameters(node_reference.graph, node_reference.node):
        p.fasten(NodeReference(node_reference.graph, n))


def discard_useless_components(G: nx.MultiDiGraph) -> None:
    """Removes unconnected and unreached components"""

    # generate a MultiDiGraph with the provided edges and unconnect all the tree
    # except the first
    def multi_di_graph_with_unconnected_zero(edges: Iterable[tuple]) -> nx.MultiDiGraph:
        """Builds a copy of the genome with the root linked to one tree."""
        h = nx.MultiDiGraph()
        h.add_edges_from(edges)
        h.remove_node(NODE_ZERO)
        node_zero, first_tree = next((u, v) for u, v in G.edges(NODE_ZERO))
        h.add_edge(node_zero, first_tree)
        return h

    # generate the 2 multi di graph (the second only with syntax edges)
    H = multi_di_graph_with_unconnected_zero(G.out_edges(keys=False))
    H_syntax = multi_di_graph_with_unconnected_zero(
        (u, v) for u, v, d in G.out_edges(keys=False, data='_type') if d == SYNTAX
    )

    # remove unconnected nodes
    G.remove_nodes_from(G.nodes - H.nodes)

    # add recursively to the H and H_syntax graph the connections to the
    # subroutine subtrees
    while len(nodes_to_connect := nx.descendants(H, NODE_ZERO) - nx.descendants(H_syntax, NODE_ZERO)) != 0:
        # NOTE[GX]: fix, the nodes were visited in the order of a set, and the
        # tree parent was an arbitrary ancestor, so the order of the subtrees
        # depended on how the sets were built; now the nodes are sorted, and
        # the tree parent is the root of the syntactic tree (18-dec-2026)
        for n in sorted(nodes_to_connect):
            if n in H_syntax.nodes:
                # the ancestors form a chain, with a single root with no
                # parent in the tree, but NODE_ZERO, once it is connected
                (tree_parent,) = [
                    a
                    for a in nx.ancestors(H_syntax, n) | {n}
                    if a != NODE_ZERO and not set(H_syntax.predecessors(a)) - {NODE_ZERO}
                ]
            else:
                tree_parent = n
            H.add_edge(NODE_ZERO, tree_parent)
            H_syntax.add_edge(NODE_ZERO, tree_parent)

    # removes the nodes not useful (nodes that are not descendants of the first
    # tree or there are not part of subroutines called by the first tree)
    nodes_to_remove = H.nodes - (nx.descendants(H, NODE_ZERO) | {NODE_ZERO})
    G.remove_nodes_from(sorted(nodes_to_remove))


def get_parent_frame_dictionary(genome: nx.MultiDiGraph) -> dict:
    """Returns, for each node, the frames from the top down to the node."""

    @lru_cache(1024)
    def get_parent_frame_dictionary_cached(G: nx.MultiDiGraph, nodes_list: tuple[int, ...]) -> dict:
        """Returns the (cached) parent frames of the nodes."""
        tree = make_digraph_cached(tuple(G.nodes), tuple((u, v) for u, v, k in G.edges(data='_type') if k == SYNTAX))
        assert nx.is_branching(tree) and nx.is_weakly_connected(tree), f"{PARANOIA_SYSTEM_ERROR}: Not a valid genome"
        parent_frames = dict()
        for node, path in nx.single_source_dijkstra_path(tree, NODE_ZERO).items():
            parent_frames[node] = tuple(G.nodes[n]['_selement'].__class__ for n in path)
        return parent_frames

    return get_parent_frame_dictionary_cached(genome, tuple(genome.nodes))


@lru_cache(1024)
def make_digraph_cached(nodes: tuple[int, ...], edges: tuple[tuple[int, int], ...]) -> nx.DiGraph:
    """Creates a directed graph from a list of nodes and a list of edges,
    trying to exploit lru_cache using hashable nodes and edges"""
    # TODO[gx]: the use frozen_set for nodes/edge should be evaluated
    tree = nx.DiGraph()
    tree.add_nodes_from(nodes)
    tree.add_edges_from(edges)
    return tree


def get_syntactic_tree(G: nx.MultiDiGraph) -> nx.DiGraph:
    r"""Returns the syntactic tree of a genome. Might not be a tree, if invalid.

    The children of each node are in the order of the `SYNTAX` edges in
    the adjacency of the genome (see `set_successors_order`). The graph is
    cached and shared by all the callers: it must not be modified.
    """
    nodes = tuple(G.nodes)
    edges = tuple((u, v) for u, v, k in G.edges(data='_type') if k == SYNTAX)
    tree = _mk_digraph_cached(nodes, edges)
    return tree


@lru_cache(1024)
def _mk_digraph_cached(nodes: Iterable[int], edges: Iterable[tuple[int, int]]) -> nx.DiGraph:
    """Builds a digraph from nodes and edges."""
    tree = nx.DiGraph()
    tree.add_nodes_from(nodes)
    tree.add_edges_from(edges)
    return tree
