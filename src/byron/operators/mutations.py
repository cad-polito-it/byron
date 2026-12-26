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

"""Mutations: genetic operators that change a clone of a single parent.

Besides the operators on bunches and frames, and the three that change the
form of an alternative, of macros, of frames or of parameters, one parameter
mutation is created for each `Parameter*ABC` class of
`byron.classes.parameter`, plus `parameter_mutation_any` for all the
parameters: e.g.,
`parameter_mutation_array` mutates only `ParameterArrayABC` parameters (see
`_parameter_kinds`). A new ABC in that module gets its mutation, without any
list to update. The names of the generated operators are added to `__all__`
and to the globals of the module when it is imported, so static analyzers,
such as ty or the completion of an IDE, do not see them.
"""

# NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
from __future__ import annotations

# NOTE: the order of the operators is the order of their definition, not of
# `__all__`: `shuffle_frame` keeps the place of the old `shuffle_subsections`,
# the alternative mutations follow it, and the parameter mutations are
# appended at the end of the module, since it drives the random choices of the
# EAs
# NOTE[GX]: `generic_parameter_mutation` and `array_parameter_mutation` are
# now `parameter_mutation_any` and `parameter_mutation_array`, created with
# the other parameter mutations by `_register_parameter_mutations`
# (22-dec-2026)
__all__ = [
    'add_macro_to_bunch',
    'frame_alternative_mutation',
    'macro_alternative_mutation',
    'parameter_alternative_mutation',
    'remove_macro_from_bunch',
    'shuffle_frame',
    'shuffle_macrobunch',
]

import re
from collections import Counter
from collections.abc import Callable, Sequence
from math import floor

from networkx import MultiDiGraph

from byron.classes import (
    FrameAlternative,
    FrameBunch,
    FrameSequence,
    Individual,
    Macro,
    MacroAlternative,
    MacroBunch,
    NodeReference,
    NodeView,
    ParameterABC,
    ParameterAlternative,
)
from byron.global_symbols import PARANOIA_VALUE_ERROR, SYNTAX
from byron.operators.graph_tools import change_macro_form, initialize_subtree, unroll_selement
from byron.operators.xover_tools import (
    _change_frame_form,
    _is_local_reference,
    _macro_alternatives,
    _other_frame_forms,
    _repair_references,
)
from byron.randy import rrandom
from byron.registry import genetic_operator
from byron.tools.graph import get_successors, remove_nodes, set_successors_order
from byron.tools.selector import select_nodes
from byron.user_messages import ByronOperatorFailure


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

    G.add_edge(node, new_macro.node, _type=SYNTAX)
    # NOTE[GX]: move the new macro to its place before initializing it, so
    # that its local references see their true siblings (18-dec-2026)
    if len(macros_in_bunch) > 0:
        i = rrandom.random_int(0, len(macros_in_bunch) + 1)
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
    # NOTE[GX]: fix, the DFS also follows LINK edges, and removed macros outside
    # the bunch, e.g., from the tree of a frame parameter (17-dec-2026)
    # NOTE[GX]: the macros of the bunch that are not referenced, in phenotype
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
    remove_nodes(G, [node])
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

    # NOTE[GX]: was shuffle_subsections, which swapped only the child frames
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


# =[ ALTERNATIVE MUTATIONS ]==================================================


# NOTE[GX]: these three change the alternative itself, always, and never pass
# the mutation down to its current form (25-dec-2026)
@genetic_operator(num_parents=1)
def macro_alternative_mutation(parent: Individual, strength: float = 1.0) -> list[Individual]:
    """Gives another form to a random alternative of macros of a clone.

    The alternative is drawn uniformly among those with at least two forms,
    including the ones nested in the current form of another. Its new form is
    drawn uniformly among the others, and gets new random parameters. The node
    keeps its place, and the references to it stay, unless they do not accept
    the new form: those get a new target.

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
        If no alternative of macros can change, or if a reference cannot get
        a new target.
    """

    offspring = parent.clone
    G = offspring.genome
    candidates = [(n, a) for n in select_nodes(G, element=MacroAlternative) for a in _macro_alternatives(G, n)]
    if not candidates:
        raise ByronOperatorFailure("No alternative of macros with another form")
    node, alternative = rrandom.choice(candidates)
    change_macro_form(NodeReference(G, node), alternative)
    _repair_references(G)
    return [offspring]


@genetic_operator(num_parents=1)
def frame_alternative_mutation(parent: Individual, strength: float = 1.0) -> list[Individual]:
    """Gives another form to a random alternative of frames of a clone.

    The alternative, which may be a rule built by `bnf`, is drawn uniformly
    among those with at least two forms. The subtree of its current form is
    replaced by a new random one, of a form drawn uniformly among the others.
    The references into the old subtree get a new target.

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
        If no alternative of frames can change, if the new subtree would be
        nested too deep, or if a reference cannot get a new target.
    """

    offspring = parent.clone
    G = offspring.genome
    candidates = [n for n in select_nodes(G, element=FrameAlternative) if _other_frame_forms(G, n)]
    if not candidates:
        raise ByronOperatorFailure("No alternative of frames with another form")
    _change_frame_form(G, rrandom.choice(candidates))
    _repair_references(G)
    return [offspring]


@genetic_operator(num_parents=1)
def parameter_alternative_mutation(parent: Individual, strength: float = 1.0) -> list[Individual]:
    """Gives another form to a random alternative of parameters of a clone.

    The alternative is drawn uniformly among those with at least two forms,
    including the ones nested in the current form of another; those inside a
    shared parameter are left to `parameter_mutation_shared`. Its new form is
    drawn uniformly among the others, and gets a random value.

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
        If no alternative of parameters can change.
    """

    offspring = parent.clone
    G = offspring.genome
    candidates = [
        alternative
        for n in select_nodes(G, parameter=ParameterAlternative)
        for p in G.nodes[n].values()
        if isinstance(p, ParameterAlternative)
        for alternative in p.levels
        if any(a is not type(alternative.form) for a in alternative.ALTERNATIVES)
    ]
    if not candidates:
        raise ByronOperatorFailure("No alternative of parameters with another form")
    rrandom.choice(candidates).change_form()
    return [offspring]


# =[ HELPERS ]================================================================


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
        p.value not in p.reference.potential_targets
        for n in nodes
        for p in G.nodes[n].values()
        if _is_local_reference(p)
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

    return bool(_swappable_groups(view.graph, view.id))


# =[ PARAMETER MUTATIONS ]====================================================


def _parameter_mutation(
    parent: Individual, strength: float = 1.0, *, parameter: type[ParameterABC] = ParameterABC
) -> list[Individual]:
    """Mutates one random parameter of a given type of a clone of the parent.

    Picks a parameter uniformly at random among the instances of `parameter`
    in the clone, and calls its `mutate` once with the given strength. If
    the value does not change, the offspring equals the parent, and the
    `@genetic_operator` wrapper drops it: the call aborts. With the default
    `ParameterABC`, the candidates are those of `Individual.parameters`, in
    the same order.

    Parameters
    ----------
    parent : Individual
        The individual to mutate; it is cloned and left untouched.
    strength : float
        The strength of the mutation, passed to `mutate`.
    parameter : type[ParameterABC]
        The type of the candidate parameters.

    Returns
    -------
    list[Individual]
        A list containing one offspring individual.

    Raises
    ------
    ByronOperatorFailure
        If the individual has no parameter of the type.
    """

    offspring = parent.clone
    G = offspring.genome
    candidates = [
        p
        for n in select_nodes(G, parameter=parameter, include_zero=True, order='genome')
        for p in G.nodes[n].values()
        # NOTE[GX]: a counter numbered at dump can't change (26-dec-2026)
        if isinstance(p, parameter) and not p.NUMBERED_AT_DUMP
    ]
    if not candidates:
        raise ByronOperatorFailure(f"No {parameter.__name__} parameter")

    rrandom.choice(candidates).mutate(strength=strength)
    return [offspring]


def _parameter_kinds() -> list[tuple[str, type[ParameterABC]]]:
    """Lists the kinds of parameters that get a mutation of their own.

    The kinds are the classes `Parameter<Name>ABC` defined in
    `byron.classes.parameter`, `ParameterABC` excluded, in the order of
    their definition, each named by `<Name>` in snake case, e.g.,
    `local_reference` for `ParameterLocalReferenceABC`; then `any`, for
    `ParameterABC`. Only that module is read: the subclasses of
    `ParameterABC` also include the classes the factories create while a
    script runs, in an order that depends on the script.

    Returns
    -------
    list[tuple[str, type[ParameterABC]]]
        The name of each kind, and its class.
    """

    from byron.classes import parameter as module

    # the namespace of a module keeps the order of the definitions
    kinds = [
        (re.sub(r'(?<!^)(?=[A-Z])', '_', match[1]).lower(), obj)
        for name, obj in vars(module).items()
        if isinstance(obj, type)
        and issubclass(obj, ParameterABC)
        and obj is not ParameterABC
        and obj.__module__ == module.__name__
        and (match := re.fullmatch(r'Parameter(\w+)ABC', name))
    ]
    return [*kinds, ('any', ParameterABC)]


def _make_parameter_mutation(parameter: type[ParameterABC], name: str) -> Callable[..., list[Individual]]:
    """Creates the genetic operator that mutates one parameter of a type.

    The operator calls `_parameter_mutation` with `parameter`. It is named
    before it is registered, since `genetic_operator` registers it by
    module and qualified name.

    Parameters
    ----------
    parameter : type[ParameterABC]
        The type of the parameters the operator mutates.
    name : str
        The name of the operator, `parameter_mutation_<kind>`.

    Returns
    -------
    Callable[..., list[Individual]]
        The operator, registered with `num_parents=1`.
    """

    def operator(parent: Individual, strength: float = 1.0) -> list[Individual]:
        """Mutates the parameter in a copy of the parent."""
        return _parameter_mutation(parent, strength=strength, parameter=parameter)

    operator.__name__ = operator.__qualname__ = name
    operator.__doc__ = (
        f"Mutates one random {parameter.__name__} parameter of a clone of the parent (see `_parameter_mutation`)."
    )
    return genetic_operator(num_parents=1)(operator)


def _register_parameter_mutations() -> list[str]:
    """Creates a parameter mutation for each kind of `_parameter_kinds`.

    Each operator is added to the globals of the module, so that it can be
    imported, e.g., `from byron.operators.mutations import
    parameter_mutation_any`, and used as `byron.op.parameter_mutation_any`.

    Returns
    -------
    list[str]
        The names of the operators, in the order of the kinds, to append to
        `__all__`.
    """

    names = list()
    for kind, parameter in _parameter_kinds():
        name = f'parameter_mutation_{kind}'
        globals()[name] = _make_parameter_mutation(parameter, name)
        names.append(name)
    return names


__all__ += _register_parameter_mutations()
