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

#############################################################################
# HISTORY
# v1 / June 2023 / Squillero (GX)

# NOTE: not sorted on purpose: `shuffle_frame` keeps the place of the old
# `shuffle_subsections`, since the order of the operators drives the random
# choices of the EAs
__all__ = [  # noqa: RUF022
    'add_macro_to_bunch',
    'array_parameter_mutation',
    'generic_parameter_mutation',
    'remove_macro_from_bunch',
    'shuffle_macrobunch',
    'shuffle_frame',
]

from collections import Counter
from collections.abc import Sequence
from math import floor

from networkx import MultiDiGraph

from byron.classes import *
from byron.global_symbols import *
from byron.global_symbols import PARANOIA_VALUE_ERROR
from byron.operators.graph_tools import *
from byron.randy import rrandom
from byron.registry import *
from byron.tools.graph import *
from byron.tools.selector import select_nodes
from byron.user_messages import *


@genetic_operator(num_parents=1)
def generic_parameter_mutation(parent: Individual, strength: float = 1.0) -> list[Individual]:
    """Mutates one randomly chosen parameter of a clone of the parent.

    Picks a parameter uniformly at random among all the parameters of the
    clone and calls its `mutate` once with the given strength. If the value
    does not change, the offspring equals the parent, and the
    `@genetic_operator` wrapper drops it: the call aborts.

    Parameters
    ----------
    parent : Individual
        The individual to mutate; it is cloned and left untouched.
    strength : float
        The strength of the mutation, passed to `mutate`.

    Returns
    -------
    list[Individual]
        A list containing one offspring individual.

    Raises
    ------
    ByronOperatorFailure
        If the individual has no parameters.
    """

    offspring = parent.clone
    if not offspring.parameters:
        raise ByronOperatorFailure("No parameters")

    # NOTE[CC]: an unchanged value is no longer checked here: the wrapper
    # drops any offspring equal to its parent (22-dec-2026)
    parameter = rrandom.choice(offspring.parameters)
    parameter.mutate(strength=strength)
    return [offspring]


@genetic_operator(num_parents=1)
def array_parameter_mutation(parent: Individual, strength: float = 1.0) -> list[Individual]:
    """Mutates one randomly chosen array parameter of a clone of the parent.

    Like `generic_parameter_mutation`, but only `ParameterArrayABC`
    parameters are candidates. If the value does not change, the call
    aborts, as for any operator whose offspring equals its parent.

    Parameters
    ----------
    parent : Individual
        The individual to mutate; it is cloned and left untouched.
    strength : float
        The strength of the mutation, passed to `mutate`.

    Returns
    -------
    list[Individual]
        A list containing one offspring individual.

    Raises
    ------
    ByronOperatorFailure
        If the individual has no array parameters.
    """

    offspring = parent.clone
    G = offspring.genome
    candidates = [
        p
        for n in select_nodes(G, parameter=ParameterArrayABC, include_zero=True, order='genome')
        for p in G.nodes[n].values()
        if isinstance(p, ParameterArrayABC)
    ]
    if not candidates:
        raise ByronOperatorFailure("No array parameters")

    parameter = rrandom.choice(candidates)
    parameter.mutate(strength=strength)
    return [offspring]


@genetic_operator(num_parents=1)
def add_macro_to_bunch(parent: Individual, strength: float = 1.0) -> list[Individual]:
    """Adds a random macro to a randomly chosen bunch of a clone of the parent.

    The bunch is chosen among the `MacroBunch` nodes that can still grow.
    The macro type is drawn from the bunch's `POOL`, its parameters are
    initialized, and it is inserted at a random position among the
    successors of the bunch.

    Parameters
    ----------
    parent : Individual
        The individual to mutate; it is cloned and left untouched.
    strength : float
        Unused, kept for API consistency.

    Returns
    -------
    list[Individual]
        A list containing one offspring individual.

    Raises
    ------
    ByronOperatorFailure
        If no bunch can grow.
    """

    offspring = parent.clone
    G = offspring.genome
    candidates = list(select_nodes(G, element=MacroBunch, growable=True, order='genome'))
    if not candidates:
        raise ByronOperatorFailure

    node = rrandom.choice(candidates)
    macros_in_bunch = list(get_successors(NodeReference(G, node)))
    new_macro_type = rrandom.choice(G.nodes[node]['_selement'].POOL)
    new_macro = unroll_selement(new_macro_type, G)

    G.add_edge(node, new_macro.node, _type=FRAMEWORK)
    # NOTE[CC]: move the new macro to its place before initializing it, so
    # that its local references see their true siblings (18-dec-2026)
    if len(macros_in_bunch) > 0:
        i = rrandom.random_int(0, len(macros_in_bunch) + 1)  # NOTE[CC]: fix L13 (17-dec-2026)
        set_successors_order(NodeReference(G, node), macros_in_bunch[:i] + [new_macro.node] + macros_in_bunch[i:])
    initialize_subtree(new_macro)
    return [offspring]


@genetic_operator(num_parents=1)
def remove_macro_from_bunch(parent: Individual, strength: float = 1.0) -> list[Individual]:
    """Removes a macro from a randomly chosen bunch of a clone of the parent.

    The bunch is chosen among the `MacroBunch` nodes that can still shrink,
    and the macro among those of its subtree that are not the target of a
    reference. Candidates are sorted from the most to the least common
    macro type, and only the last `strength` fraction of them is eligible.

    Parameters
    ----------
    parent : Individual
        The individual to mutate; it is cloned and left untouched.
    strength : float
        The fraction of candidates eligible for removal, favoring the least
        common macro types; 1.0 makes all candidates eligible.

    Returns
    -------
    list[Individual]
        A list containing one offspring individual.

    Raises
    ------
    ByronOperatorFailure
        If no bunch can shrink, or it holds no removable macro.
    """

    offspring = parent.clone
    G = offspring.genome
    frame_candidates = list(select_nodes(G, element=MacroBunch, shrinkable=True, order='genome'))
    if not frame_candidates:
        raise ByronOperatorFailure
    frame_node = rrandom.choice(frame_candidates)
    # NOTE[CC]: fix, the DFS also follows LINK edges, and removed macros outside
    # the bunch, e.g., from the tree of a frame parameter (17-dec-2026)
    # NOTE[CC]: the macros of the bunch that are not referenced, in phenotype
    # order; the DFS of the genome could reach a later child before an
    # earlier one through a reference. Macros are leaves of the structure
    # tree, so the macros of the subtree are the children (21-dec-2026)
    candidates = [
        (n, G.nodes[n]['_selement'].BYRON_CLASS_NAME)
        for n in select_nodes(G, element=Macro, within=frame_node, referenced=False)
    ]

    if not candidates:
        raise ByronOperatorFailure

    frequency_candidates = [
        c[0] for c in sorted(candidates, key=lambda x: Counter(i[1] for i in candidates)[x[1]], reverse=True)
    ]

    node = rrandom.choice(frequency_candidates[floor(len(frequency_candidates) * (1 - strength)) :])
    remove_nodes(G, [node])  # NOTE[CC]: fix M21 (18-dec-2026)
    return [offspring]


@genetic_operator(num_parents=1)
def shuffle_macrobunch(parent: Individual, strength: float = 1.0) -> list[Individual]:
    """Swaps macros inside a randomly chosen bunch of a clone of the parent.

    The bunch is chosen among the `MacroBunch` nodes with at least two
    macros. Two distinct macros are swapped; then more pairs are swapped
    while the order of the macros equals the original one, or while fewer
    than `len(bunch) - 1` swaps were done and a random draw is below
    `strength`. Only the order changes: macros, parameters and references
    stay as they are. If a local reference ends up outside its allowed
    targets (e.g., a backward-only jump now pointing forward), the operator
    aborts.

    Parameters
    ----------
    parent : Individual
        The individual to mutate; it is cloned and left untouched.
    strength : float
        The probability of each extra swap, up to `len(bunch) - 1` swaps in
        all; the lower, the fewer the swaps beyond the first.

    Returns
    -------
    list[Individual]
        A list containing one offspring individual.

    Raises
    ------
    ByronOperatorFailure
        If no bunch holds at least two macros, or if the new order breaks
        the constraints of a local reference.
    """

    offspring = parent.clone
    G = offspring.genome
    candidates = list(select_nodes(G, element=MacroBunch, min_children=2, order='genome'))
    if not candidates:
        raise ByronOperatorFailure

    node = rrandom.choice(candidates)
    macros = _swap_random_pairs(get_successors(NodeReference(G, node)), strength)
    set_successors_order(NodeReference(G, node), macros)
    if _has_broken_local_references(G, macros):
        raise ByronOperatorFailure
    return [offspring]


@genetic_operator(num_parents=1)
def shuffle_frame(parent: Individual, strength: float = 1.0) -> list[Individual]:
    """Swaps children inside a random frame of a clone of the parent.

    The frame is drawn among those with two children that may trade places:
    a `FrameBunch` with at least two children, any of which may take the
    place of another, or a `FrameSequence` with two children of the same
    class, frames or macros, since the grammar fixes the class at each
    position of a sequence. In a sequence, one such class is drawn. The
    children are swapped as in `shuffle_macrobunch`; the macros of a
    `MacroBunch` are left to `shuffle_macrobunch`. Only the order changes:
    the subtrees of the children, their parameters and their references
    stay as they are.

    Parameters
    ----------
    parent : Individual
        The individual to mutate; it is cloned and left untouched.
    strength : float
        The probability of each extra swap, up to one less than the number
        of children that may trade places; the lower, the fewer the swaps
        beyond the first.

    Returns
    -------
    list[Individual]
        A list containing one offspring individual.

    Raises
    ------
    ByronOperatorFailure
        If no frame has two children that may trade places, or if the new
        order breaks the constraints of a local reference among the children.
    """

    # NOTE[CC]: was shuffle_subsections, which swapped only the child frames
    # of a frame; now any children that may trade places, macros of a
    # sequence included (22-dec-2026)
    offspring = parent.clone
    G = offspring.genome
    candidates = list(
        select_nodes(G, element=(FrameBunch, FrameSequence), where=_has_swappable_children, order='genome')
    )
    if not candidates:
        raise ByronOperatorFailure("No frame with children that may trade places")

    node = rrandom.choice(candidates)
    children = list(get_successors(NodeReference(G, node)))
    slots = rrandom.choice(_swappable_groups(G, node))
    for i, c in zip(slots, _swap_random_pairs([children[i] for i in slots], strength), strict=True):
        children[i] = c
    set_successors_order(NodeReference(G, node), children)

    # the validity checks see neither the order of a sequence nor the
    # direction of a local reference
    section = G.nodes[node]['_selement']
    assert not isinstance(section, FrameSequence) or all(
        type(G.nodes[c]['_selement']) is t for c, t in zip(children, section.SEQUENCE)
    ), f"{PARANOIA_VALUE_ERROR}: the swap broke the order of the sequence {section!r}"
    if _has_broken_local_references(G, children):
        raise ByronOperatorFailure("A local reference lost its allowed target")
    return [offspring]


def _swap_random_pairs(items: Sequence[int], strength: float) -> list[int]:
    """Swaps random pairs of items until their order changes.

    Two distinct positions are swapped; then more pairs are swapped while
    the order equals the original one, or while fewer than `len(items) - 1`
    swaps were done and a random draw is below `strength`. The cap keeps
    the loop finite with `strength` 1, and `len(items) - 1` swaps can reach
    any permutation.

    Parameters
    ----------
    items : Sequence[int]
        The items, at least two; they are not modified.
    strength : float
        The probability of each extra swap.

    Returns
    -------
    list[int]
        The items in the new order.
    """

    assert len(items) >= 2, f"{PARANOIA_VALUE_ERROR}: Can't swap {len(items)} items: expected at least 2"
    original = list(items)
    items = list(items)
    swaps = 0
    while items == original or (swaps < len(items) - 1 and rrandom.random_float() < strength):
        # two distinct positions: j is drawn among the len - 1 others
        i = rrandom.random_int(0, len(items))
        j = rrandom.random_int(0, len(items) - 1)
        if j >= i:
            j += 1
        items[i], items[j] = items[j], items[i]
        swaps += 1
    return items


def _has_broken_local_references(G: MultiDiGraph, nodes: Sequence[int]) -> bool:
    """Checks whether a local reference of the nodes has a forbidden target.

    A local reference keeps its target when its node moves, so a
    backward-only reference can end up pointing forward. The validity
    checks do not notice it, as they only require a target.
    """

    return any(
        p.value not in p.potential_targets
        for n in nodes
        for p in G.nodes[n].values()
        if isinstance(p, ParameterStructuralABC) and hasattr(type(p), 'potential_targets')
    )


def _swappable_groups(G: MultiDiGraph, node: int) -> list[list[int]]:
    """The groups of positions of the children of a frame that may trade places.

    In a `FrameBunch`, all the positions, if there are at least two; in a
    `FrameSequence`, the positions of each class that holds at least two
    children, in the order of their first child; in any other node, none.
    """

    children = list(get_successors(NodeReference(G, node)))
    element = G.nodes[node]['_selement']
    if isinstance(element, FrameBunch):
        return [list(range(len(children)))] if len(children) >= 2 else []
    if not isinstance(element, FrameSequence):
        return []
    groups: dict[type, list[int]] = dict()
    for i, c in enumerate(children):
        groups.setdefault(type(G.nodes[c]['_selement']), list()).append(i)
    return [g for g in groups.values() if len(g) >= 2]


def _has_swappable_children(view: NodeView) -> bool:
    """Tells whether a frame has two children that may trade places."""

    return bool(_swappable_groups(view.graph, view.node))
