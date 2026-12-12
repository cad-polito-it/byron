###################################|###|####################################
#   _____                          |   |                                   #
#  |  __ \--.--.----.-----.-----.  |===|  This file is part of Byron, an   #
#  |  __ <  |  |   _|  _  |     |  |___|  evolutionary source-code fuzzer. #
#  |____/ ___  |__| |_____|__|__|   ).(   Version 0.8a1 "Don Juan"         #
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

#############################################################################
# HISTORY
# v1 / June 2023 / Squillero (GX)

__all__ = ['add_macro_to_bunch', 'array_parameter_mutation', 'generic_parameter_mutation', 'remove_macro_from_bunch']

from collections import Counter
from copy import deepcopy
from math import floor

from networkx import dfs_preorder_nodes

from byron.classes import *
from byron.global_symbols import *
from byron.operators.graph_tools import *
from byron.randy import rrandom
from byron.registry import *
from byron.tools.graph import *
from byron.user_messages import *


@genetic_operator(num_parents=1)
def generic_parameter_mutation(parent: Individual, strength: float = 1.0) -> list[Individual]:
    """Mutates one randomly chosen parameter of a clone of the parent.

    Picks a parameter uniformly at random among all the parameters of the
    clone and calls its `mutate` once with the given strength. With a
    positive `strength` the new value must differ from the old one, while
    with `strength` 0 an unchanged value is accepted.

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
        If the individual has no parameters, or if `strength` is positive
        and `mutate` left the value unchanged.
    """

    offspring = parent.clone
    if not offspring.parameters:
        raise ByronOperatorFailure

    parameter = rrandom.choice(offspring.parameters)
    old_value = deepcopy(parameter.value)
    parameter.mutate(strength=strength)
    if strength > 0 and parameter.value == old_value:
        raise ByronOperatorFailure

    return [offspring]


@genetic_operator(num_parents=1)
def array_parameter_mutation(parent: Individual, strength: float = 1.0) -> list[Individual]:
    """Mutates one randomly chosen array parameter of a clone of the parent.

    Like `generic_parameter_mutation`, but only `ParameterArrayABC`
    parameters are candidates, and an unchanged value is always accepted.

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
    candidates = [p for p in offspring.parameters if isinstance(p, ParameterArrayABC)]
    if not candidates:
        raise ByronOperatorFailure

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
    candidates = [
        n
        for n in offspring.genome
        if isinstance(G.nodes[n]['_selement'], MacroBunch) and G.out_degree[n] < G.nodes[n]['_selement'].SIZE[1] - 1
    ]
    if not candidates:
        raise ByronOperatorFailure

    node = rrandom.choice(candidates)
    macros_in_bunch = list(get_successors(NodeReference(G, node)))
    new_macro_type = rrandom.choice(G.nodes[node]['_selement'].POOL)
    new_macro = unroll_selement(new_macro_type, G)

    G.add_edge(node, new_macro.node, _type=FRAMEWORK)
    initialize_subtree(new_macro)
    if len(macros_in_bunch) > 0:
        i = rrandom.random_int(0, len(macros_in_bunch))
        set_successors_order(NodeReference(G, node), macros_in_bunch[:i] + [new_macro.node] + macros_in_bunch[i:])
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
    frame_candidates = [
        n
        for n in offspring.genome
        if isinstance(G.nodes[n]['_selement'], MacroBunch) and G.out_degree[n] > G.nodes[n]['_selement'].SIZE[0]
    ]
    if not frame_candidates:
        raise ByronOperatorFailure
    frame_node = rrandom.choice(frame_candidates)
    candidates = [
        (n, G.nodes[n]['_selement'].BYRON_CLASS_NAME)
        for n in dfs_preorder_nodes(G, frame_node)
        if isinstance(G.nodes[n]['_selement'], Macro) and G.in_degree(n) == 1
    ]

    if not candidates:
        raise ByronOperatorFailure

    frequency_candidates = [
        c[0] for c in sorted(candidates, key=lambda x: Counter(i[1] for i in candidates)[x[1]], reverse=True)
    ]

    node = rrandom.choice(frequency_candidates[floor(len(frequency_candidates) * (1 - strength)) :])
    G.remove_node(node)
    return [offspring]
