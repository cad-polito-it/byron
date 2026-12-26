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

# NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
from __future__ import annotations

__all__ = ["NodeView"]

from dataclasses import dataclass
from functools import cached_property

import networkx as nx

import byron.user_messages  # noqa: F401
from byron.classes.node import Node
from byron.classes.node_reference import NodeReference
from byron.classes.parameter import ParameterABC
from byron.classes.selement import SElement
from byron.classes.value_bag import ValueBag
from byron.global_symbols import DEFAULT_EXTRA_PARAMETERS, MACRO, SYNTAX
from byron.tools.graph import get_syntactic_tree

# NOTE[GX]: Rewritten almost from scratch taking advantage of 'dataclasses'
# (py>=3.7) and '@cached_property' (py>=3.8)


@dataclass(frozen=True, slots=False)
class NodeView:
    """A lazy, read-only view to almost all node information."""

    ref: NodeReference

    def __str__(self) -> str:
        return str(self.ref.node)

    @property
    def safe_dump(self) -> str:
        """Dumps the node, retrying with the offending parameters made safe."""
        if self.ref.graph.nodes[self.ref.node]['_type'] == MACRO:
            extra_parameters = DEFAULT_EXTRA_PARAMETERS | self.ref.graph.nodes[self.ref.node]
            extra_parameters |= {'_node': NodeView(self.ref)}
            dumped = None
            while dumped is None:
                try:
                    dumped = self.ref.graph.nodes[self.ref.node]['_selement'].dump(ValueBag(extra_parameters))
                except KeyError as k:
                    if k.args[0] in extra_parameters:
                        return '?'
                    extra_parameters[k.args[0]] = '{' + k.args[0] + '}'
                except Exception as e:
                    return f'{e}'
        else:
            dumped = str(self.ref.graph.nodes[self.ref.node]['_selement'].__class__)
        return dumped

    @property
    def graph(self) -> nx.classes.MultiDiGraph:
        """The genome the node belongs to."""
        return self.ref.graph

    # NOTE[GX]: was `node`, which returned the `Node` and printed as `n2`; a
    # plain `int` takes a format spec, e.g., `{_node.id:04d}` (26-dec-2026)
    @property
    def id(self) -> int:
        """The id of the node, as a plain number."""
        return int(self.ref.node)

    @property
    def selement(self) -> SElement:
        """The structural element (frame or macro) of the node."""
        return self.ref.graph.nodes[self.ref.node]['_selement']

    @property
    def type_(self) -> type:
        """The class of the structural element of the node."""
        return self.ref.graph.nodes[self.ref.node]['_selement'].__class__

    @property
    def node_type(self) -> type:
        """The type of the node (i.e., frame or macro)."""
        return self.ref.graph.nodes[self.ref.node]['_type']

    @property
    def path_string(self) -> str:
        """The names of the frames from the top to the node, dot-separated."""
        return ".".join(f"{nv}" for nv in self.path[1:])

    @cached_property
    def node_attributes(self) -> ValueBag:
        """The attributes of the node, as stored in the genome."""
        return dict(self.ref.graph.nodes[self.ref.node])

    @cached_property
    def p(self) -> ValueBag:
        """The values of the parameters of the node, by name."""
        return ValueBag(
            {k: v.value for k, v in self.ref.graph.nodes[self.ref.node].items() if isinstance(v, ParameterABC)}
        )

    @cached_property
    def tree(self) -> nx.DiGraph:
        """The syntactic tree of the genome."""
        return get_syntactic_tree(self.ref.graph)

    @cached_property
    def parent(self) -> NodeView:
        """NodeView of the parent in the syntactic tree"""
        parent = next((u for u, v, k in self.ref.graph.in_edges(self.ref.node, data='_type') if k == SYNTAX), 0)
        return NodeView(NodeReference(self.ref.graph, parent))

    @property
    def children(self) -> list[NodeView]:
        """NodeViews of all children in the syntactic tree"""
        return [
            NodeView(NodeReference(self.ref.graph, v))
            for u, v, d in self.ref.graph.out_edges(self.ref.node, data='_type')
            if d == SYNTAX
        ]

    @cached_property
    def path(self) -> tuple[NodeView]:
        """The NodeViews of the nodes from the top frame to the node."""
        path = list()
        node = self.ref.node
        while node > 0:
            path.append(NodeView(NodeReference(self.ref.graph, node)))
            node = next(u for u, v, k in self.ref.graph.in_edges(node, data='_type') if k == SYNTAX)
        path.append(NodeView(NodeReference(self.ref.graph, node)))
        return tuple(reversed(path))

    @cached_property
    def typepath(self) -> tuple[type[SElement], ...]:
        """The TypePath: the classes of the elements along the path."""
        return tuple(type(nv.selement) for nv in self.path)

    @cached_property
    def out_degree(self) -> int:
        """Number of successors in the syntactic tree"""
        return sum(1 for u, v, k in self.ref.graph.out_edges(self.ref.node, data='_type') if k == SYNTAX)

    @property
    def fields(self) -> list[str]:
        """The sorted names of the public fields of the view."""
        return sorted(k for k in self.__dir__() if k[0] != '_')

    @staticmethod
    def make(G: nx.MultiDiGraph, n: int | Node) -> NodeView:
        """Builds a view of node `n` of the genome `G`."""
        return NodeView(NodeReference(G, Node(n)))
