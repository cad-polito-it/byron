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

"""Crossovers between the macro bunches of two individuals.

Each crossover picks a `MacroBunch` in each parent, and mixes their macros
into two offspring: the first offspring is a clone of the first parent whose
bunch takes some macros of the second, and vice versa. The two bunches must
share their context, the last elements of their TypePath (the ClassPath),
whose length is `limit_context`:

- 1: the class of the bunch only;
- 2: the class of the bunch and of the frame above it;
- 3: the class of the bunch and of the two frames above it;
- 0 or `None`: the whole TypePath, from `MacroZero`.

The TypePath always ends with the class of the bunch, so two bunches of
different classes are never mixed: the macros of a bunch must come from its
`POOL`, and no node check would catch a stranger.

Each crossover is registered in four variants, which differ only in
`limit_context`: `_exact` (`None`), `_approx_1` (2), `_approx_2` (3) and
`_any` (1). They are the only names the module exports.

The references of the macros follow them. A local reference keeps the offset
of its target within the bunch (e.g., the macro two places before), and is
applied again in the new bunch. A global reference whose target lies in a
tree hung from node zero other than the body, such as a procedure, takes a
copy of that tree in the offspring; a frame parameter takes a copy of its
packed tree. Any other reference, and any reference without a legal target
afterward, gets a new one.
"""

# NOTE: not sorted on purpose. `byron.sys.get_operators()` lists operators in
# import order, and that order drives the random choices of the EAs: sorting
# would change the individuals generated from a given seed.
__all__ = [  # noqa: RUF022
    'macro_bunch_swap_exact',
    'macro_bunch_swap_approx_1',
    'macro_bunch_swap_approx_2',
    'macro_bunch_swap_any',
    'macro_bunch_one_cut_equal_exact',
    'macro_bunch_one_cut_equal_approx_1',
    'macro_bunch_one_cut_equal_approx_2',
    'macro_bunch_one_cut_equal_any',
    'macro_bunch_one_cut_different_exact',
    'macro_bunch_one_cut_different_approx_1',
    'macro_bunch_one_cut_different_approx_2',
    'macro_bunch_one_cut_different_any',
    'macro_bunch_two_cut_exact',
    'macro_bunch_two_cut_approx_1',
    'macro_bunch_two_cut_approx_2',
    'macro_bunch_two_cut_any',
    'macro_bunch_uniform_exact',
    'macro_bunch_uniform_approx_1',
    'macro_bunch_uniform_approx_2',
    'macro_bunch_uniform_any',
]

from collections.abc import Callable
from typing import Any

import networkx as nx

from byron.classes.frame import MacroBunch
from byron.classes.individual import Individual
from byron.classes.node_reference import NodeReference
from byron.global_symbols import FRAMEWORK, PARANOIA_VALUE_ERROR
from byron.operators.xover_tools import (
    _children,
    _clone_ids,
    _content,
    _context,
    _copy_global_targets,
    _copy_subtrees,
    _is_local_reference,
    _repair_references,
    _subtree,
)
from byron.randy import rrandom
from byron.registry import genetic_operator
from byron.tools.graph import remove_nodes, set_successors_order
from byron.tools.selector import select_nodes
from byron.user_messages import ByronOperatorFailure

# a plan lists the macros of a new bunch as (parent, index): the index-th
# child of the bunch of parent 0 or 1
type _Plan = list[tuple[int, int]]

# =[ SWAP ]===================================================================


@genetic_operator(num_parents=2)
def macro_bunch_swap_exact(
    parent1: Individual, parent2: Individual, *args: Any, strength: float = 1.0, **kwargs: Any
) -> list[Individual]:
    """Swap crossover of two bunches with the same TypePath (see `_swap`)."""
    return _swap(parent1, parent2, *args, strength=strength, **(kwargs | {'limit_context': None}))


@genetic_operator(num_parents=2)
def macro_bunch_swap_approx_1(
    parent1: Individual, parent2: Individual, *args: Any, strength: float = 1.0, **kwargs: Any
) -> list[Individual]:
    """Swap crossover of two bunches with the same parent (see `_swap`)."""
    return _swap(parent1, parent2, *args, strength=strength, **(kwargs | {'limit_context': 2}))


@genetic_operator(num_parents=2)
def macro_bunch_swap_approx_2(
    parent1: Individual, parent2: Individual, *args: Any, strength: float = 1.0, **kwargs: Any
) -> list[Individual]:
    """Swap crossover of two bunches with the same two ancestors.

    See `_swap`.
    """
    return _swap(parent1, parent2, *args, strength=strength, **(kwargs | {'limit_context': 3}))


@genetic_operator(num_parents=2)
def macro_bunch_swap_any(
    parent1: Individual, parent2: Individual, *args: Any, strength: float = 1.0, **kwargs: Any
) -> list[Individual]:
    """Swap crossover of two bunches of the same class (see `_swap`)."""
    return _swap(parent1, parent2, *args, strength=strength, **(kwargs | {'limit_context': 1}))


# =[ ONE CUT, EQUAL SIZES ]===================================================


@genetic_operator(num_parents=2)
def macro_bunch_one_cut_equal_exact(
    parent1: Individual, parent2: Individual, *args: Any, strength: float = 1.0, **kwargs: Any
) -> list[Individual]:
    """One-cut crossover of two bunches with the same TypePath and size.

    See `_one_cut_equal`.
    """
    return _one_cut_equal(parent1, parent2, *args, strength=strength, **(kwargs | {'limit_context': None}))


@genetic_operator(num_parents=2)
def macro_bunch_one_cut_equal_approx_1(
    parent1: Individual, parent2: Individual, *args: Any, strength: float = 1.0, **kwargs: Any
) -> list[Individual]:
    """One-cut crossover of two bunches with the same parent and size.

    See `_one_cut_equal`.
    """
    return _one_cut_equal(parent1, parent2, *args, strength=strength, **(kwargs | {'limit_context': 2}))


@genetic_operator(num_parents=2)
def macro_bunch_one_cut_equal_approx_2(
    parent1: Individual, parent2: Individual, *args: Any, strength: float = 1.0, **kwargs: Any
) -> list[Individual]:
    """One-cut crossover of two bunches with the same two ancestors and size.

    See `_one_cut_equal`.
    """
    return _one_cut_equal(parent1, parent2, *args, strength=strength, **(kwargs | {'limit_context': 3}))


@genetic_operator(num_parents=2)
def macro_bunch_one_cut_equal_any(
    parent1: Individual, parent2: Individual, *args: Any, strength: float = 1.0, **kwargs: Any
) -> list[Individual]:
    """One-cut crossover of two bunches of the same class and size.

    See `_one_cut_equal`.
    """
    return _one_cut_equal(parent1, parent2, *args, strength=strength, **(kwargs | {'limit_context': 1}))


# =[ ONE CUT, DIFFERENT SIZES ]===============================================


@genetic_operator(num_parents=2)
def macro_bunch_one_cut_different_exact(
    parent1: Individual, parent2: Individual, *args: Any, strength: float = 1.0, **kwargs: Any
) -> list[Individual]:
    """Two-point one-cut crossover of two bunches with the same TypePath.

    See `_one_cut_different`.
    """
    return _one_cut_different(parent1, parent2, *args, strength=strength, **(kwargs | {'limit_context': None}))


@genetic_operator(num_parents=2)
def macro_bunch_one_cut_different_approx_1(
    parent1: Individual, parent2: Individual, *args: Any, strength: float = 1.0, **kwargs: Any
) -> list[Individual]:
    """Two-point one-cut crossover of two bunches with the same parent.

    See `_one_cut_different`.
    """
    return _one_cut_different(parent1, parent2, *args, strength=strength, **(kwargs | {'limit_context': 2}))


@genetic_operator(num_parents=2)
def macro_bunch_one_cut_different_approx_2(
    parent1: Individual, parent2: Individual, *args: Any, strength: float = 1.0, **kwargs: Any
) -> list[Individual]:
    """Two-point one-cut crossover of two bunches with the same two ancestors.

    See `_one_cut_different`.
    """
    return _one_cut_different(parent1, parent2, *args, strength=strength, **(kwargs | {'limit_context': 3}))


@genetic_operator(num_parents=2)
def macro_bunch_one_cut_different_any(
    parent1: Individual, parent2: Individual, *args: Any, strength: float = 1.0, **kwargs: Any
) -> list[Individual]:
    """Two-point one-cut crossover of two bunches of the same class.

    See `_one_cut_different`.
    """
    return _one_cut_different(parent1, parent2, *args, strength=strength, **(kwargs | {'limit_context': 1}))


# =[ TWO CUTS ]===============================================================


@genetic_operator(num_parents=2)
def macro_bunch_two_cut_exact(
    parent1: Individual, parent2: Individual, *args: Any, strength: float = 1.0, **kwargs: Any
) -> list[Individual]:
    """Two-cut crossover of two bunches with the same TypePath.

    See `_two_cut`.
    """
    return _two_cut(parent1, parent2, *args, strength=strength, **(kwargs | {'limit_context': None}))


@genetic_operator(num_parents=2)
def macro_bunch_two_cut_approx_1(
    parent1: Individual, parent2: Individual, *args: Any, strength: float = 1.0, **kwargs: Any
) -> list[Individual]:
    """Two-cut crossover of two bunches with the same parent.

    See `_two_cut`.
    """
    return _two_cut(parent1, parent2, *args, strength=strength, **(kwargs | {'limit_context': 2}))


@genetic_operator(num_parents=2)
def macro_bunch_two_cut_approx_2(
    parent1: Individual, parent2: Individual, *args: Any, strength: float = 1.0, **kwargs: Any
) -> list[Individual]:
    """Two-cut crossover of two bunches with the same two ancestors.

    See `_two_cut`.
    """
    return _two_cut(parent1, parent2, *args, strength=strength, **(kwargs | {'limit_context': 3}))


@genetic_operator(num_parents=2)
def macro_bunch_two_cut_any(
    parent1: Individual, parent2: Individual, *args: Any, strength: float = 1.0, **kwargs: Any
) -> list[Individual]:
    """Two-cut crossover of two bunches of the same class (see `_two_cut`)."""
    return _two_cut(parent1, parent2, *args, strength=strength, **(kwargs | {'limit_context': 1}))


# =[ UNIFORM ]================================================================


@genetic_operator(num_parents=2)
def macro_bunch_uniform_exact(
    parent1: Individual, parent2: Individual, *args: Any, strength: float = 1.0, **kwargs: Any
) -> list[Individual]:
    """Uniform crossover of two bunches with the same TypePath and size.

    See `_uniform`.
    """
    return _uniform(parent1, parent2, *args, strength=strength, **(kwargs | {'limit_context': None}))


@genetic_operator(num_parents=2)
def macro_bunch_uniform_approx_1(
    parent1: Individual, parent2: Individual, *args: Any, strength: float = 1.0, **kwargs: Any
) -> list[Individual]:
    """Uniform crossover of two bunches with the same parent and size.

    See `_uniform`.
    """
    return _uniform(parent1, parent2, *args, strength=strength, **(kwargs | {'limit_context': 2}))


@genetic_operator(num_parents=2)
def macro_bunch_uniform_approx_2(
    parent1: Individual, parent2: Individual, *args: Any, strength: float = 1.0, **kwargs: Any
) -> list[Individual]:
    """Uniform crossover of two bunches with the same two ancestors and size.

    See `_uniform`.
    """
    return _uniform(parent1, parent2, *args, strength=strength, **(kwargs | {'limit_context': 3}))


@genetic_operator(num_parents=2)
def macro_bunch_uniform_any(
    parent1: Individual, parent2: Individual, *args: Any, strength: float = 1.0, **kwargs: Any
) -> list[Individual]:
    """Uniform crossover of two bunches of the same class and size.

    See `_uniform`.
    """
    return _uniform(parent1, parent2, *args, strength=strength, **(kwargs | {'limit_context': 1}))


# =[ THE CROSSOVERS ]=========================================================


def _swap(
    parent1: Individual, parent2: Individual, strength: float = 1.0, *, limit_context: int | None
) -> list[Individual]:
    """Swaps macros in the same positions of two bunches.

    A position `i` that both bunches have is drawn, and the `i`-th macro of
    each bunch goes to the other. More positions, never the same twice, are
    swapped while a random draw is below `strength`, until none is left. The
    sizes of the bunches do not change.

    Parameters
    ----------
    parent1, parent2 : Individual
        The parents.
    strength : float
        The probability of swapping one more position.
    limit_context : int or None
        How many elements of the TypePath the two bunches must share.

    Returns
    -------
    list[Individual]
        The two offspring.

    Raises
    ------
    ByronOperatorFailure
        If the parents have no compatible pair of non-empty bunches, if the
        offspring equal their parents, or if a reference cannot get a new
        target.
    """

    def draw(n1: int, n2: int, size: tuple[int, int]) -> tuple[_Plan, _Plan]:
        plan1, plan2 = [(0, i) for i in range(n1)], [(1, i) for i in range(n2)]
        positions = list(range(min(n1, n2)))
        while True:
            i = positions.pop(rrandom.random_int(0, len(positions)))
            plan1[i], plan2[i] = plan2[i], plan1[i]
            if not positions or rrandom.random_float(0, 1) >= strength:
                return plan1, plan2

    return _crossover(parent1, parent2, limit_context, lambda n1, n2, size: n1 > 0 and n2 > 0, draw)


def _one_cut_equal(
    parent1: Individual, parent2: Individual, strength: float = 1.0, *, limit_context: int | None
) -> list[Individual]:
    """One-cut crossover of two bunches of the same size.

    A cut `P`, strictly inside the bunches, is drawn: the first offspring
    takes the macros of the first bunch before `P`, then those of the second
    bunch from `P` on; the second offspring takes the other macros.

    Parameters
    ----------
    parent1, parent2 : Individual
        The parents.
    strength : float
        Unused, kept for API consistency.
    limit_context : int or None
        How many elements of the TypePath the two bunches must share.

    Returns
    -------
    list[Individual]
        The two offspring.

    Raises
    ------
    ByronOperatorFailure
        If the parents have no compatible pair of bunches of the same size,
        with at least two macros, if the offspring equal their parents, or
        if a reference cannot get a new target.
    """

    def draw(n1: int, n2: int, size: tuple[int, int]) -> tuple[_Plan, _Plan]:
        cut = rrandom.random_int(1, n1)
        return _join((0, 0, cut), (1, cut, n2)), _join((1, 0, cut), (0, cut, n1))

    return _crossover(parent1, parent2, limit_context, lambda n1, n2, size: n1 == n2 >= 2, draw)


def _one_cut_different(
    parent1: Individual, parent2: Individual, strength: float = 1.0, *, limit_context: int | None
) -> list[Individual]:
    """One-cut crossover of two bunches, with a cut in each bunch.

    A cut `P1` in the first bunch and a cut `P2` in the second are drawn:
    the first offspring takes the macros of the first bunch before `P1`,
    then those of the second bunch from `P2` on; the second offspring takes
    the other macros. The cuts are drawn uniformly among those that give
    two bunches of legal size, except the two that just exchange the
    bunches.

    Parameters
    ----------
    parent1, parent2 : Individual
        The parents.
    strength : float
        Unused, kept for API consistency.
    limit_context : int or None
        How many elements of the TypePath the two bunches must share.

    Returns
    -------
    list[Individual]
        The two offspring.

    Raises
    ------
    ByronOperatorFailure
        If the parents have no compatible pair of bunches with a legal cut,
        if the offspring equal their parents, or if a reference cannot get a
        new target.
    """

    def draw(n1: int, n2: int, size: tuple[int, int]) -> tuple[_Plan, _Plan]:
        cut1, cut2 = rrandom.choice(_one_cuts(n1, n2, size))
        return _join((0, 0, cut1), (1, cut2, n2)), _join((1, 0, cut2), (0, cut1, n1))

    return _crossover(parent1, parent2, limit_context, lambda n1, n2, size: bool(_one_cuts(n1, n2, size)), draw)


def _two_cut(
    parent1: Individual, parent2: Individual, strength: float = 1.0, *, limit_context: int | None
) -> list[Individual]:
    """Two-cut crossover of two bunches: the middle segments are exchanged.

    Two cuts `P11 < P12` in the first bunch and two cuts `P21 < P22` in the
    second are drawn: the first offspring takes the macros of the first
    bunch before `P11`, those of the second bunch from `P21` to `P22`, and
    those of the first bunch from `P12` on; the second offspring takes the
    macros of the second bunch before `P21`, those of the first from `P11`
    to `P12`, and those of the second from `P22` on. The cuts are drawn
    uniformly among those that give two bunches of legal size, except those
    that just exchange the bunches.

    Parameters
    ----------
    parent1, parent2 : Individual
        The parents.
    strength : float
        Unused, kept for API consistency.
    limit_context : int or None
        How many elements of the TypePath the two bunches must share.

    Returns
    -------
    list[Individual]
        The two offspring.

    Raises
    ------
    ByronOperatorFailure
        If the parents have no compatible pair of bunches with a legal cut,
        if the offspring equal their parents, or if a reference cannot get a
        new target.
    """

    def draw(n1: int, n2: int, size: tuple[int, int]) -> tuple[_Plan, _Plan]:
        lengths = _two_cut_lengths(n1, n2, size)
        total = sum(w for _, _, w in lengths)
        k = rrandom.random_int(0, total)
        for length1, length2, weight in lengths:
            if k < weight:
                break
            k -= weight
        start1 = rrandom.random_int(0, n1 - length1 + 1)
        start2 = rrandom.random_int(0, n2 - length2 + 1)
        end1, end2 = start1 + length1, start2 + length2
        plan1 = _join((0, 0, start1), (1, start2, end2), (0, end1, n1))
        plan2 = _join((1, 0, start2), (0, start1, end1), (1, end2, n2))
        return plan1, plan2

    return _crossover(parent1, parent2, limit_context, lambda n1, n2, size: bool(_two_cut_lengths(n1, n2, size)), draw)


def _uniform(
    parent1: Individual, parent2: Individual, strength: float = 1.0, *, limit_context: int | None
) -> list[Individual]:
    """Uniform crossover of two bunches of the same size.

    Each position of the first offspring takes, with probability
    `strength / 2`, the macro of the second bunch, and otherwise keeps the
    macro of the first; the second offspring takes the other macro of each
    position. With the default strength, a classic uniform crossover.

    Parameters
    ----------
    parent1, parent2 : Individual
        The parents.
    strength : float
        Twice the probability of taking each macro from the other bunch.
    limit_context : int or None
        How many elements of the TypePath the two bunches must share.

    Returns
    -------
    list[Individual]
        The two offspring.

    Raises
    ------
    ByronOperatorFailure
        If the parents have no compatible pair of non-empty bunches of the
        same size, if the offspring equal their parents, or if a reference
        cannot get a new target.
    """

    def draw(n1: int, n2: int, size: tuple[int, int]) -> tuple[_Plan, _Plan]:
        swapped = [rrandom.random_float(0, 1) < strength / 2 for _ in range(n1)]
        plan1 = [(1, i) if s else (0, i) for i, s in enumerate(swapped)]
        plan2 = [(0, i) if s else (1, i) for i, s in enumerate(swapped)]
        return plan1, plan2

    return _crossover(parent1, parent2, limit_context, lambda n1, n2, size: n1 == n2 > 0, draw)


# =[ PRIVATE FUNCTIONS ]======================================================


def _crossover(
    parent1: Individual,
    parent2: Individual,
    limit_context: int | None,
    accept: Callable[[int, int, tuple[int, int]], bool],
    draw: Callable[[int, int, tuple[int, int]], tuple[_Plan, _Plan]],
) -> list[Individual]:
    """Runs a crossover between two bunches: the steps they all share.

    Picks a pair of compatible bunches whose sizes `accept` takes, asks
    `draw` for the plans of the two new bunches, and builds the two
    offspring. Both functions get the numbers of macros of the two bunches
    and their legal range of sizes (see `_size`).

    Raises
    ------
    ByronOperatorFailure
        If no pair is compatible, if `draw` fails, if the offspring equal
        their parents, or if a reference cannot get a new target.
    """
    assert limit_context is None or limit_context >= 0, (
        f"{PARANOIA_VALUE_ERROR}: invalid limit_context {limit_context!r}: expected None or a non-negative int"
    )
    genomes = parent1.genome, parent2.genome
    bunches = _choose_pair(*genomes, limit_context, accept)
    children = _children(genomes[0], bunches[0]), _children(genomes[1], bunches[1])
    plans = draw(len(children[0]), len(children[1]), _size(genomes[0], bunches[0]))

    offsets = _local_offsets(genomes[0], children[0]), _local_offsets(genomes[1], children[1])
    offspring = [parent1.clone, parent2.clone]
    unchanged = True
    for receiver in (0, 1):
        # a clone has new node ids, in the same order (see `_clone_ids`)
        G = offspring[receiver].genome
        clone_id = _clone_ids(genomes[receiver], G)
        bunch = clone_id[bunches[receiver]]
        own = [clone_id[c] for c in children[receiver]]
        donor = 1 - receiver
        _assemble(G, bunch, own, genomes[donor], children[donor], receiver, plans[receiver], offsets)
        unchanged &= _content(G, [bunch]) == _content(genomes[receiver], [bunches[receiver]])
    if unchanged:
        raise ByronOperatorFailure("The offspring equal their parents")
    return offspring


def _choose_pair(
    G1: nx.MultiDiGraph,
    G2: nx.MultiDiGraph,
    limit_context: int | None,
    accept: Callable[[int, int, tuple[int, int]], bool],
) -> tuple[int, int]:
    """Draws a pair of compatible macro bunches, one in each genome.

    Two bunches are compatible if they have the same context (see
    `_context`), and if `accept` takes their numbers of macros and their
    legal range of sizes; the context ends with the class of the bunch, so
    the two bunches have the same range. The pairs
    are listed in the preorder of the two genomes, and drawn uniformly.

    Raises
    ------
    ByronOperatorFailure
        If no pair is compatible.
    """

    def describe(G: nx.MultiDiGraph) -> list[tuple[int, tuple[type, ...], int]]:
        return [(b, _context(G, b, limit_context), len(_children(G, b))) for b in select_nodes(G, element=MacroBunch)]

    pairs = [
        (b1, b2)
        for b1, c1, n1 in describe(G1)
        for b2, c2, n2 in describe(G2)
        if c1 == c2 and accept(n1, n2, _size(G1, b1))
    ]
    if not pairs:
        raise ByronOperatorFailure("No compatible pair of macro bunches")
    return rrandom.choice(pairs)


def _local_offsets(G: nx.MultiDiGraph, children: list[int]) -> list[dict[str, int]]:
    """The offsets of the targets of the local references of some siblings.

    For each child of a bunch, maps the key of each of its local references
    that has a target to the position of the target among the children,
    minus the position of the child: -1 is the previous macro, 0 the macro
    itself.
    """
    position = {c: i for i, c in enumerate(children)}
    return [
        {k: position[p.value] - i for k, p in G.nodes[c].items() if _is_local_reference(p) and p.value in position}
        for i, c in enumerate(children)
    ]


def _assemble(
    G: nx.MultiDiGraph,
    bunch: int,
    own: list[int],
    donor: nx.MultiDiGraph,
    donor_children: list[int],
    receiver: int,
    plan: _Plan,
    offsets: tuple[list[dict[str, int]], list[dict[str, int]]],
) -> None:
    """Gives a bunch of an offspring the macros of a plan.

    `G` is a clone of the genome of parent `receiver`, the other parent is
    the donor. The macros of the plan taken from the receiver are kept, its
    other macros are removed, and those taken from the donor are copied,
    with the packed trees of their frame parameters and the trees that
    their global references need (see `_copy_global_targets`). Then every
    local reference of the new bunch gets the macro at the same offset it
    had in its old bunch, if the new bunch has one, and every reference
    without a legal target gets a new one.

    Parameters
    ----------
    G : nx.MultiDiGraph
        The genome of the offspring, changed in place.
    bunch : int
        The bunch of the offspring, in `G`.
    own : list[int]
        The children of the bunch, in `G`, before the change.
    donor : nx.MultiDiGraph
        The genome of the other parent.
    donor_children : list[int]
        The children of the bunch of the donor.
    receiver : int
        The parent, 0 or 1, of which `G` is a clone.
    plan : _Plan
        The macros of the new bunch, in order.
    offsets : tuple
        For each parent, the local offsets of the children of its bunch
        (see `_local_offsets`).

    Raises
    ------
    ByronOperatorFailure
        If a reference cannot get a new target.
    """
    taken = [i for p, i in plan if p != receiver]
    old = [donor_children[i] for i in taken]
    copies: dict[int, int] = dict()
    new = _copy_subtrees(donor, old, G, copies=copies)
    _copy_global_targets(donor, old, G, new, copies)

    kept = {own[i] for p, i in plan if p == receiver}
    remove_nodes(G, [n for c in own if c not in kept for n in _subtree(G, c)])
    for node in new:
        G.add_edge(bunch, node, _type=FRAMEWORK)
    copy_of = dict(zip(taken, new))
    new_children = [own[i] if p == receiver else copy_of[i] for p, i in plan]
    set_successors_order(NodeReference(G, bunch), new_children)

    for position, (p, i) in enumerate(plan):
        for key, offset in offsets[p][i].items():
            target = position + offset
            G.nodes[new_children[position]][key].value = new_children[target] if 0 <= target < len(plan) else None
    _repair_references(G)


def _join(*segments: tuple[int, int, int]) -> _Plan:
    """The plan of the segments `(parent, start, end)` of two bunches."""
    return [(parent, i) for parent, start, end in segments for i in range(start, end)]


def _is_legal_size(n: int, size: tuple[int, int]) -> bool:
    """Tells whether a bunch may hold `n` macros, both bounds included."""
    return size[0] <= n <= size[1]


def _size(G: nx.MultiDiGraph, bunch: int) -> tuple[int, int]:
    """The least and the greatest number of macros of a bunch, both legal.

    `SIZE` is a half-open range.
    """
    size = G.nodes[bunch]['_selement'].SIZE
    return size[0], size[1] - 1


def _one_cuts(n1: int, n2: int, size: tuple[int, int]) -> list[tuple[int, int]]:
    """The legal cuts of a one-cut crossover of two bunches of any size.

    A cut `(P1, P2)` gives the bunches `B1[:P1] + B2[P2:]` and `B2[:P2] +
    B1[P1:]`: it is legal if both sizes are legal, and if it is not one of
    the two cuts that just exchange the bunches, `(0, 0)` and `(n1, n2)`.
    """
    return [
        (cut1, cut2)
        for cut1 in range(n1 + 1)
        for cut2 in range(n2 + 1)
        if _is_legal_size(cut1 + n2 - cut2, size)
        and _is_legal_size(cut2 + n1 - cut1, size)
        and (cut1, cut2) not in ((0, 0), (n1, n2))
    ]


def _two_cut_lengths(n1: int, n2: int, size: tuple[int, int]) -> list[tuple[int, int, int]]:
    """The legal lengths of the segments of a two-cut crossover, weighted.

    Each item is `(L1, L2, weight)`: exchanging a segment of `L1` macros of
    the first bunch with one of `L2` macros of the second gives two bunches
    of legal size, and the two segments can be placed in `weight` ways,
    `(n1 - L1 + 1) * (n2 - L2 + 1)`. Drawing the lengths with these weights,
    then the places uniformly, makes all the legal cuts equally likely.
    Exchanging the whole bunches is excluded.
    """
    return [
        (length1, length2, (n1 - length1 + 1) * (n2 - length2 + 1))
        for length1 in range(1, n1 + 1)
        for length2 in range(1, n2 + 1)
        if _is_legal_size(n1 - length1 + length2, size)
        and _is_legal_size(n2 - length2 + length1, size)
        and (length1, length2) != (n1, n2)
    ]
