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

__all__ = ['NODE_ZERO', 'Node']

from typing import Self

import networkx as nx

from byron.classes.ids import IDS


class Node(int):
    r"""Simple helper to guarantee Node ids uniqueness"""

    __slots__ = []

    def __new__(cls, node_id: int | None = None) -> Self:
        if node_id is not None:
            return int.__new__(cls, node_id)
        return int.__new__(cls, IDS.next('node'))  # NOTE[CC]: see ids.py (17-dec-2026)

    def __repr__(self) -> str:
        return f'n{int(self)}'

    @staticmethod
    def reset_labels(G: nx.MultiDiGraph) -> None:
        """Sets the graph node labels to unique numbers.

        The order of the nodes and of the edges is kept, and so is the order
        of the children of each node in the structure tree.
        """
        from byron.classes.node_reference import NodeReference
        from byron.tools.graph import fasten_subtree_parameters

        new_labels = {k: Node() for k in G.nodes if k != NODE_ZERO}
        # NOTE[CC]: fix H5, `nx.relabel_nodes(copy=False)` moved
        # each relabeled child to the end of the adjacency of its parent, and
        # lost the order of the children (18-dec-2026)
        _relabel_nodes_ordered(G, new_labels, G)
        for k, v in new_labels.items():
            G.nodes[v]['%old_label'] = k
        fasten_subtree_parameters(NodeReference(G, NODE_ZERO))

    @staticmethod
    def relabel_to_canonic_form(G: nx.MultiDiGraph) -> nx.MultiDiGraph:
        """Sets the graph node labels to canonical labels.

        Nodes are numbered in the depth-first preorder of the structure tree
        from `NODE_ZERO`, i.e., in the order of the phenotype, then the nodes
        it does not reach, if any, in graph order.
        """
        from byron.classes.node_reference import NodeReference
        from byron.tools.graph import fasten_subtree_parameters, get_structure

        # NOTE[CC]: number the nodes in the order of the phenotype, not in
        # graph order, so that the same structure gets the same labels
        # (18-dec-2026)
        order = list(nx.dfs_preorder_nodes(get_structure(G), NODE_ZERO)) if NODE_ZERO in G else list()
        reached = set(order)
        order += [n for n in G.nodes if n not in reached]
        new_labels = {k: Node(i) for i, k in enumerate(order)}
        H = G.__class__()
        H.add_nodes_from(new_labels.values())  # the copy lists nodes by label
        G = _relabel_nodes_ordered(G, new_labels, H)
        for k, v in new_labels.items():
            G.nodes[v]['%old_label'] = k
        fasten_subtree_parameters(NodeReference(G, NODE_ZERO))
        return G


def _relabel_nodes_ordered(G: nx.MultiDiGraph, mapping: dict, H: nx.MultiDiGraph) -> nx.MultiDiGraph:
    """Relabels the nodes of a genome, keeping the order of nodes and edges.

    The order of the edges in the adjacency of a node is the order of its
    children in the structure tree, which `nx.relabel_nodes` does not keep
    when it works in place.

    Parameters
    ----------
    G : nx.MultiDiGraph
        The genome.
    mapping : dict
        The new label of each node; nodes not in it keep their label.
    H : nx.MultiDiGraph
        The graph that receives the relabeled genome: `G` itself to relabel
        in place, or an empty graph to get a copy. The attribute dictionaries
        are copied, but the objects in them are shared.

    Returns
    -------
    nx.MultiDiGraph
        `H`.
    """
    nodes = [(mapping.get(n, n), d) for n, d in G.nodes(data=True)]
    edges = [(mapping.get(u, u), mapping.get(v, v), k, d) for u, v, k, d in G.edges(keys=True, data=True)]
    if H is G:
        G.remove_nodes_from(list(G.nodes))
    else:
        H.graph.update(G.graph)
    H.add_nodes_from(nodes)
    H.add_edges_from(edges)
    return H


NODE_ZERO = Node(0)
