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
# v1 / December 2026 / Claude Code (CC)

"""Graph tools not used by any genetic operator, nor elsewhere in Byron.

Moved here from `ea_tools.py`; still exported by `byron.operators`.
"""

__all__ = [
    'group_parameters_on_classpath',
    'group_selements',
    'merge_individuals',
]

from collections import defaultdict
from collections.abc import Sequence

import networkx as nx

from byron.classes.individual import Individual
from byron.classes.macro import Macro
from byron.classes.node import NODE_ZERO
from byron.classes.node_reference import NodeReference
from byron.classes.parameter import ParameterABC
from byron.classes.readymade_macros import MacroZero
from byron.classes.selement import SElement
from byron.global_symbols import FRAMEWORK, MACRO, PARANOIA_VALUE_ERROR
from byron.tools.graph import fasten_subtree_parameters


def _parent(G: nx.MultiDiGraph, n: int) -> int:
    """Returns the framework parent of a node, or `NODE_ZERO` if it has none."""
    return next((u for u, v, t in G.in_edges(n, data='_type') if t == FRAMEWORK), NODE_ZERO)


def _is_head(G: nx.MultiDiGraph, n: int) -> bool:
    """Checks whether the first macro above a node is a `MacroZero`."""
    n = _parent(G, n)
    while G.nodes[n]['_type'] != MACRO:
        n = _parent(G, n)
    return isinstance(G.nodes[n]['_selement'], MacroZero)


def _is_target(G: nx.MultiDiGraph, n: int) -> bool:
    """Checks whether a node is the target of a reference (fan-in > 1)."""
    return G.in_degree(n) > 1


def group_selements(
    individuals: Sequence[Individual], choosy: bool = False, only_direct_targets: bool = False, only_heads: bool = False
) -> dict[type[SElement] | tuple[type[SElement], ...], dict[Individual, list[int]]]:
    """Groups the nodes of some individuals by selement type.

    Parameters
    ----------
    individuals : Sequence[Individual]
        The individuals to scan.
    choosy : bool
        If true, the key is the tuple of selement types on the path from
        `NODE_ZERO` to the node, instead of the type of the node alone.
    only_direct_targets : bool
        If true, only nodes that are the target of a reference are kept.
    only_heads : bool
        If true, only nodes whose first macro above is a `MacroZero` are
        kept.

    Returns
    -------
    dict
        A dictionary `{key: {individual: [nodes]}}`, without `MacroZero`
        and empty entries.
    """

    partial_filters = []
    if only_direct_targets:
        # only nodes that are targets (i.e., with fanin > 1)
        partial_filters.append(lambda G, n: _is_target(G, n))
    if only_heads:
        # only nodes that are heads (i.e., the first node of a macro)
        partial_filters.append(lambda G, n: _is_head(G, n))
    node_filter = lambda G, n: all(f(G, n) for f in partial_filters)

    if choosy:
        # group based on type path
        make_index = lambda G, path: tuple(G.nodes[v]['_selement'].__class__ for v in path)
    else:
        # group based on type
        make_index = lambda G, path: ind.genome.nodes[path[-1]]['_selement'].__class__

    groups: defaultdict[type[SElement] | tuple[type[SElement], ...], defaultdict[Individual, list[int]]] = defaultdict(
        lambda: defaultdict(list)
    )
    for ind in individuals:
        for node, path in nx.single_source_dijkstra_path(ind.genome, 0).items():
            if node_filter(ind.genome, node):
                # thanks dimitri!!!!
                groups[make_index(ind.genome, path)][ind].append(node)

    # remove NodeZero
    groups.pop(MacroZero, None)
    groups.pop((MacroZero,), None)
    # remove entries with empty values
    cleaned = {macro: {p: v for p, v in values.items() if v} for macro, values in groups.items()}

    return {k: v for k, v in cleaned.items() if v}


def group_parameters_on_classpath(
    individuals: Sequence[Individual], *, parameter_type: type[ParameterABC] | None = None
) -> dict[tuple[type[SElement], ...], dict[Individual, list[ParameterABC]]]:
    """Groups the macro parameters of some individuals by type path.

    Like `group_parameters_on_macro`, but only macro nodes are scanned, and
    the key is the tuple of selement types on the path from `NODE_ZERO` to
    the macro, so the same macro in different contexts lands in different
    groups.

    Parameters
    ----------
    individuals : Sequence[Individual]
        The individuals to scan.
    parameter_type : type[ParameterABC] | None
        If given, only parameters of this type are considered.

    Returns
    -------
    dict
        A dictionary `{type_path: {individual: [parameters]}}`, without
        empty entries.
    """

    if parameter_type is None:
        parameter_type = ParameterABC
    groups: defaultdict[tuple[type[SElement], ...], defaultdict[Individual, list[ParameterABC]]] = defaultdict(
        lambda: defaultdict(list)
    )
    for ind in individuals:
        assert set(ind.structure_tree.nodes) == set(ind.genome.nodes), (
            f"{PARANOIA_VALUE_ERROR}: the structure tree does not hold every node of the genome"
        )
        for node, path in (
            (n, p)
            for n, p in nx.single_source_dijkstra_path(ind.structure_tree, 0).items()
            if isinstance(ind.genome.nodes[n]['_selement'], Macro)
        ):
            groups[tuple(ind.genome.nodes[v]['_selement'].__class__ for v in path)][ind].extend(
                [p for p in ind.genome.nodes[node].values() if isinstance(p, parameter_type)]
            )
    # remove entries with empty values
    cleaned = {path: {p: v for p, v in values.items() if v} for path, values in groups.items()}
    return {k: v for k, v in cleaned.items() if v}


def merge_individuals(individuals: list[Individual]) -> Individual:
    """Merges some individuals into one, sharing a single `NODE_ZERO`.

    The genome of the result is the disjoint union of all the genomes, with
    every top-level subtree attached to the first `NODE_ZERO`.
    """

    merge = individuals[0].clone
    merge._genome = nx.convert_node_labels_to_integers(merge._genome)
    for n in merge._genome.nodes:
        merge._genome.nodes[n]['_parent'] = 0
    for ind in individuals[1:]:
        new_nodezero = len(merge._genome)
        merge._genome = nx.disjoint_union(merge._genome, ind._genome)
        for u, v in merge._genome.edges(new_nodezero):
            merge._genome.add_edge(NODE_ZERO, v, _type=FRAMEWORK)
        merge._genome.remove_node(new_nodezero)
        for n in range(new_nodezero):
            pass
    fasten_subtree_parameters(NodeReference(merge._genome, NODE_ZERO))
    return merge
