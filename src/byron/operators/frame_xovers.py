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

"""Crossovers that swap whole subtrees between two individuals.

`swap_frame` picks a node in each parent, the two with the same context, and
exchanges the subtrees rooted at them: each offspring is a clone of one parent
in which the subtree takes the place of its own. The node may be a frame, a
bunch, or a single macro: swapping two macros exchanges their parameters, so
the references to a macro reach the content of the other. The two nodes must
share their context, the last elements of their TypePath (the ClassPath),
whose length is `limit_context`:

- 1: the class of the node only;
- 2: the class of the node and of the frame above it;
- 3: the class of the node and of the two frames above it;
- 0 or `None`: the whole TypePath, from `MacroZero`.

The TypePath always ends with the class of the node, so the two nodes are of
the same class: a bunch is never swapped with a bunch of another class, whose
`POOL` and `SIZE` might differ.

The crossover is registered in four variants, which differ only in
`limit_context`: `_exact` (`None`), `_approx_1` (2), `_approx_2` (3) and
`_any` (1). They are the only names the module exports.

The references follow the subtree. Those inside it keep their targets; a
local reference of its root keeps the offset of its target among the
siblings; a global reference whose target lies in a tree hung from node zero
other than the body, such as a procedure, takes a copy of that tree, and a
frame parameter a copy of its packed tree. A reference to a node of the old
subtree reaches the node in the same position of the new one, if it is of
the same class: the references to the old root reach the new root. Any other
reference, and any reference without a legal target afterward, gets a new
one. The crossovers that work inside a macro bunch are in
`macro_bunch_xovers`.
"""

# NOTE: not sorted on purpose. `byron.sys.get_operators()` lists operators in
# import order, and that order drives the random choices of the EAs: sorting
# would change the individuals generated from a given seed.
__all__ = [  # noqa: RUF022
    'swap_frame_exact',
    'swap_frame_approx_1',
    'swap_frame_approx_2',
    'swap_frame_any',
]

from typing import Any

import networkx as nx

from byron.classes.individual import Individual
from byron.classes.macro import Macro
from byron.classes.node import NODE_ZERO
from byron.classes.node_reference import NodeReference
from byron.classes.parameter import ParameterABC, ParameterStructuralABC
from byron.global_symbols import FRAMEWORK, LINK, PARANOIA_VALUE_ERROR
from byron.operators.xover_tools import (
    _children,
    _clone_ids,
    _content,
    _context,
    _copy_global_targets,
    _copy_subtrees,
    _is_global_reference,
    _is_local_reference,
    _repair_references,
    _root,
    _subtree,
)
from byron.randy import rrandom
from byron.registry import genetic_operator
from byron.tools.graph import get_predecessor, remove_nodes, set_successors_order
from byron.tools.selector import select_nodes
from byron.user_messages import ByronOperatorFailure

# =[ SWAP FRAME ]=============================================================


@genetic_operator(num_parents=2)
def swap_frame_exact(
    parent1: Individual, parent2: Individual, *args: Any, strength: float = 1.0, **kwargs: Any
) -> list[Individual]:
    """Swap of two subtrees whose roots have the same TypePath.

    See `_swap_frame`.
    """
    return _swap_frame(parent1, parent2, *args, strength=strength, **(kwargs | {'limit_context': None}))


@genetic_operator(num_parents=2)
def swap_frame_approx_1(
    parent1: Individual, parent2: Individual, *args: Any, strength: float = 1.0, **kwargs: Any
) -> list[Individual]:
    """Swap of two subtrees whose roots have the same class and parent class.

    See `_swap_frame`.
    """
    return _swap_frame(parent1, parent2, *args, strength=strength, **(kwargs | {'limit_context': 2}))


@genetic_operator(num_parents=2)
def swap_frame_approx_2(
    parent1: Individual, parent2: Individual, *args: Any, strength: float = 1.0, **kwargs: Any
) -> list[Individual]:
    """Swap of two subtrees whose roots have the same last three classes.

    The classes are those of the root and of its two nearest ancestors; see
    `_swap_frame`.
    """
    return _swap_frame(parent1, parent2, *args, strength=strength, **(kwargs | {'limit_context': 3}))


@genetic_operator(num_parents=2)
def swap_frame_any(
    parent1: Individual, parent2: Individual, *args: Any, strength: float = 1.0, **kwargs: Any
) -> list[Individual]:
    """Swap of two subtrees whose roots have the same class.

    See `_swap_frame`.
    """
    return _swap_frame(parent1, parent2, *args, strength=strength, **(kwargs | {'limit_context': 1}))


# =[ THE CROSSOVER ]==========================================================


def _swap_frame(
    parent1: Individual, parent2: Individual, strength: float = 1.0, *, limit_context: int | None
) -> list[Individual]:
    """Swaps two subtrees with the same context between two individuals.

    A node of each parent is drawn among the pairs with the same context
    (see `_choose_pair`): a frame, a bunch or a macro with parameters, never
    node zero nor the root of the body. Each offspring is a clone of a parent
    in which the subtree of the node is replaced, in the same position, by a
    copy of the subtree of the other node (see `_replace_subtree`).

    Parameters
    ----------
    parent1, parent2 : Individual
        The parents.
    strength : float
        Unused, kept for API consistency.
    limit_context : int or None
        How many elements of the TypePath the two nodes must share.

    Returns
    -------
    list[Individual]
        The two offspring.

    Raises
    ------
    ByronOperatorFailure
        If no pair of nodes is compatible, if the two subtrees are
        identical, or if a reference cannot get a new target.
    """
    assert limit_context is None or limit_context >= 0, (
        f"{PARANOIA_VALUE_ERROR}: invalid limit_context {limit_context!r}: expected None or a non-negative int"
    )
    genomes = parent1.genome, parent2.genome
    nodes = _choose_pair(*genomes, limit_context)
    offsets = _root_offsets(genomes[0], nodes[0]), _root_offsets(genomes[1], nodes[1])
    if _describe(genomes[0], nodes[0], offsets[0]) == _describe(genomes[1], nodes[1], offsets[1]):
        raise ByronOperatorFailure("The two subtrees are identical")

    offspring = [parent1.clone, parent2.clone]
    for receiver in (0, 1):
        # a clone has new node ids, in the same order (see `_clone_ids`)
        G = offspring[receiver].genome
        node = _clone_ids(genomes[receiver], G)[nodes[receiver]]
        donor = 1 - receiver
        _replace_subtree(G, node, genomes[donor], nodes[donor], offsets[donor])
    return offspring


# =[ PRIVATE FUNCTIONS ]======================================================


def _is_candidate(G: nx.MultiDiGraph, node: int) -> bool:
    """Tells whether the subtree of a node may be swapped.

    Every node may, but node zero, which `select_nodes` skips anyway; the
    root of the body, the tree of the top frame, since swapping it would
    just exchange the two parents; and the macros without parameters, which
    are identical to any other macro of their class.
    """
    element = G.nodes[node]['_selement']
    if isinstance(element, Macro) and not any(isinstance(p, ParameterABC) for p in G.nodes[node].values()):
        return False
    is_body = get_predecessor(NodeReference(G, node)) == NODE_ZERO and type(element) is G.graph['top_frame']
    return node != NODE_ZERO and not is_body


def _choose_pair(G1: nx.MultiDiGraph, G2: nx.MultiDiGraph, limit_context: int | None) -> tuple[int, int]:
    """Draws a pair of nodes with the same context, one in each genome.

    The candidates are the nodes that `_is_candidate` accepts, in preorder,
    grouped by their context (see `_context`). The pair is drawn uniformly
    among all the pairs with the same context, without listing them: a
    context is drawn with a weight equal to its number of pairs, then a node
    of each genome with that context.

    Raises
    ------
    ByronOperatorFailure
        If no pair is compatible.
    """

    def group(G: nx.MultiDiGraph) -> dict[tuple[type, ...], list[int]]:
        groups: dict[tuple[type, ...], list[int]] = dict()
        for node in select_nodes(G):
            if _is_candidate(G, node):
                groups.setdefault(_context(G, node, limit_context), list()).append(node)
        return groups

    groups1, groups2 = group(G1), group(G2)
    # contexts in the preorder of the first genome, never in the order of a
    # set: classes hash by their ids, which are strings
    weights = [(c, len(nodes) * len(groups2[c])) for c, nodes in groups1.items() if c in groups2]
    total = sum(w for _, w in weights)
    if not total:
        raise ByronOperatorFailure("No compatible pair of nodes")
    k = rrandom.random_int(0, total)
    for context, weight in weights:
        if k < weight:
            break
        k -= weight
    return rrandom.choice(groups1[context]), rrandom.choice(groups2[context])


def _root_offsets(G: nx.MultiDiGraph, node: int) -> dict[str, int]:
    """The offsets of the targets of the local references of a node.

    Maps the key of each local reference of the node that points to a
    sibling to the position of the target among the siblings, minus the
    position of the node: -1 is the previous sibling, 0 the node itself.
    Only a macro has parameters, so the result is empty for a frame.
    """
    siblings = _children(G, get_predecessor(NodeReference(G, node)))
    position = {s: i for i, s in enumerate(siblings)}
    here = position[node]
    return {
        k: position[p.value] - here for k, p in G.nodes[node].items() if _is_local_reference(p) and p.value in position
    }


def _describe(G: nx.MultiDiGraph, node: int, offsets: dict[str, int]) -> tuple:
    """What a subtree holds, to tell whether a swap would change anything.

    `_content` describes every reference that leaves the subtree as external;
    here, the local references of the root are also described by their
    offsets, and the global references that a swap copies along, those into
    a tree other than the body, by the content of that tree and the position
    of their target in it.
    """
    targets = list()
    for n in _subtree(G, node):
        for key, param in sorted(G.nodes[n].items()):
            if _is_global_reference(param) and param.value is not None:
                root = _root(G, param.value)
                if type(G.nodes[root]['_selement']) is not G.graph['top_frame']:
                    targets.append((key, _content(G, [root]), _subtree(G, root).index(param.value)))
    return _content(G, [node]), sorted(offsets.items()), targets


def _replace_subtree(
    G: nx.MultiDiGraph, node: int, donor: nx.MultiDiGraph, donor_node: int, offsets: dict[str, int]
) -> None:
    """Replaces the subtree of a node with a copy of a subtree of the donor.

    The copy takes the place of the old subtree among the siblings, with the
    packed trees of its frame parameters (`_copy_subtrees`) and the trees
    that its global references need (`_copy_global_targets`). The local
    references of the new root point to the sibling at the same offset they
    had in the donor, if there is one; a reference from outside into the old
    subtree reaches the node in the same preorder position of the new one,
    if it is of the same class, so that the references to the old root reach
    the new one; then every reference without a legal target gets a new one.

    Parameters
    ----------
    G : nx.MultiDiGraph
        The genome of the offspring, changed in place.
    node : int
        The root of the subtree to replace, in `G`.
    donor : nx.MultiDiGraph
        The genome of the other parent.
    donor_node : int
        The root of the subtree to copy, in `donor`.
    offsets : dict[str, int]
        The offsets of the local references of `donor_node` (see
        `_root_offsets`).

    Raises
    ------
    ByronOperatorFailure
        If a reference cannot get a new target.
    """
    parent = get_predecessor(NodeReference(G, node))
    siblings = _children(G, parent)
    position = siblings.index(node)
    # the references from outside into the old subtree, with the preorder
    # position of their target in it
    old = _subtree(G, node)
    position_of = {n: i for i, n in enumerate(old)}
    referrers = [
        (u, k, position_of[v], type(G.nodes[v]['_selement']))
        for v in old
        for u, _, k, t in G.in_edges(v, keys=True, data='_type')
        if t == LINK and u not in position_of
    ]
    remove_nodes(G, old)

    copies: dict[int, int] = dict()
    (root,) = _copy_subtrees(donor, [donor_node], G, copies=copies)
    # the copy is made in preorder, so the nodes correspond by position
    new = _subtree(G, root)
    _copy_global_targets(donor, _subtree(donor, donor_node), G, new, copies)
    G.add_edge(parent, root, _type=FRAMEWORK)
    # the phenotype follows the order of the edges, so the new subtree takes
    # the place of the old one without renumbering the following siblings;
    # if the parent is node zero, the trees copied above hang from it too,
    # and stay last, in the order of their creation
    siblings[position] = root
    placed = set(siblings)
    siblings += [c for c in _children(G, parent) if c not in placed]
    set_successors_order(NodeReference(G, parent), siblings)

    for key, offset in offsets.items():
        target = position + offset
        G.nodes[root][key].value = siblings[target] if 0 <= target < len(siblings) else None
    # a reference into the old subtree reaches the node in the same position
    # of the new one, if it is of the same class, e.g., the old root reaches
    # the new root, or a call the first macro of the new procedure
    for u, k, index, element in referrers:
        if u in G and index < len(new) and type(G.nodes[new[index]]['_selement']) is element:
            (param,) = [p for p in G.nodes[u].values() if isinstance(p, ParameterStructuralABC) and p.key == k]
            param.value = new[index]
    _repair_references(G)
