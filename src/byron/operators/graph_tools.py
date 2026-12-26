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

__all__ = [
    'change_macro_form',
    'fasten_subtree_parameters',
    'initialize_subtree',
    'unroll_individual',
    'unroll_selement',
]

from collections.abc import Sequence

import networkx as nx

from byron.classes import monitor
from byron.classes.frame import FrameABC
from byron.classes.individual import Individual
from byron.classes.macro import Macro, MacroAlternative
from byron.classes.node import NODE_ZERO, Node
from byron.classes.node_reference import NodeReference
from byron.classes.parameter import ParameterABC, ParameterSharedABC
from byron.classes.selement import SElement
from byron.global_symbols import FRAME, MACRO, PARANOIA_VALUE_ERROR, SE_DIRECTORY, SYNTAX
from byron.randy import rrandom
from byron.tools.graph import fasten_subtree_parameters, get_node_parameters
from byron.user_messages.checks import check_valid_types
from byron.user_messages.exception import ByronOperatorFailure


@monitor.failure_rate
def unroll_individual(individual: Individual, top: type[FrameABC]) -> int | None:
    """Recursively unrolls a frame as a subtree inside an individual's graph.

    Parameters
    ----------
    individual : Individual
        The individual to unroll the frame into.
    top : type[FrameABC]
        The frame type to unroll.

    Returns
    -------
    int | None
        The root node of the new subtree.
    """

    assert check_valid_types(individual, Individual)
    assert check_valid_types(top, FrameABC, Macro, subclass=True)
    assert not individual.finalized, f"{PARANOIA_VALUE_ERROR}: Individual is finalized"

    G = individual.genome
    new_node_reference = unroll_selement(top, G)
    if not new_node_reference:
        return None
    G.add_edge(NODE_ZERO, new_node_reference.node, _type=SYNTAX)
    initialize_subtree(new_node_reference)

    if individual.valid:
        return new_node_reference.node
    else:
        return None


@monitor.failure_rate
def unroll_selement(
    top: type[SElement], G: nx.classes.MultiDiGraph, depths: dict | None = None
) -> NodeReference | None:
    """Unrolls a frame or macro type as a detached subtree of a graph.

    The new subtree is not linked to any existing node, and its parameters
    are not initialized; only the structural ones are fastened.

    Parameters
    ----------
    top : type[SElement]
        The frame or macro type to unroll.
    G : nx.MultiDiGraph
        The genome graph that receives the new nodes.
    depths : dict, optional
        For each frame with a `DEPTH_LIMIT`, how many instances of it
        enclose the new subtree; none by default.

    Returns
    -------
    NodeReference | None
        A reference to the root of the new subtree, or `None` if nothing
        was unrolled.
    """

    new_node = _recursive_unroll(top, G, depths)
    if not new_node:
        return None

    fasten_subtree_parameters(NodeReference(G, new_node))
    return NodeReference(G, new_node)


def initialize_subtree(node_reference: NodeReference) -> None:
    """Gives a random initial value to all parameters of a subtree.

    Calls `mutate(1)` on every parameter in the subtree rooted at
    `node_reference`. Each parameter must still be uninitialized, unless it
    is a shared parameter: its value may come from another instance, even
    one that is no longer in the genome.
    """

    for _, p in get_node_parameters(node_reference.graph, node_reference.node):
        # NOTE[GX]: fix, the check failed when a macro took over the shared
        # value of the last one that had left the genome (25-dec-2026)
        assert p.value is None or isinstance(p, ParameterSharedABC), f"{PARANOIA_VALUE_ERROR}: {p} already initialized"
        p.mutate(1)


def change_macro_form(node_reference: NodeReference, alternative: MacroAlternative) -> None:
    """Gives another form to an alternative of macros, in its node.

    The new form is drawn uniformly among the others, and its parameters
    replace those of the old one, with random values. The node keeps its id
    and its place, so the references to it stay, but some may not accept the
    new form as a target (see `_repair_references` in `xover_tools.py`).

    Parameters
    ----------
    node_reference : NodeReference
        The node of the alternative.
    alternative : MacroAlternative
        The element of the node, or an alternative nested in its forms.

    Raises
    ------
    ByronOperatorFailure
        If there is no other form, or if a new reference has no target.
    """
    G, node = node_reference.graph, node_reference.node
    attributes = G.nodes[node]
    assert any(alternative is face for face in attributes['_selement'].faces), (
        f"{PARANOIA_VALUE_ERROR}: {alternative!r} is not in node {node}"
    )
    others = [a for a in alternative.ALTERNATIVES if a is not type(alternative.form)]
    if not others:
        raise ByronOperatorFailure("No other form for an alternative of macros")

    # take away the old parameters, with their edges and their ownerships
    for key in [k for k, p in attributes.items() if isinstance(p, ParameterABC)]:
        if attributes[key].reference is not None:
            attributes[key].reference.value = None
        parameter = attributes.pop(key)
        if isinstance(parameter, ParameterSharedABC):
            parameter.pass_ownership(G)

    _draw_form(alternative, others)
    _add_parameters(G, node)
    fasten_subtree_parameters(node_reference)
    initialize_subtree(node_reference)


# =[ PRIVATE FUNCTIONS ]======================================================


# NOTE[GX]: I'd love being reasonably generic and efficient in a recursive
# function, but I can't use `singledispatch` from `functools` because I'm
# choosing the implementation using the *value* of `top` -- it's a *type*,
def _recursive_unroll(top: type[SElement], G: nx.classes.MultiDiGraph, depths: dict | None = None) -> int:
    """Unrolls a frame or macro type over the graph, returning its root.

    `depths` counts, for each frame with a `DEPTH_LIMIT` (e.g., a `bnf`),
    how many instances of it enclose `top`.

    Raises
    ------
    ByronOperatorFailure
        If a frame would be nested in itself more than its `DEPTH_LIMIT`.
    """

    if isinstance(top, str):
        top = next(se for se in SE_DIRECTORY if se == top)
    depths = dict(depths or dict())
    limit = getattr(top, 'DEPTH_LIMIT', None)
    if limit is not None:
        depths[top] = depths.get(top, 0) + 1
        if depths[top] > limit:
            raise ByronOperatorFailure(f"{top!r} is nested more than {limit} times")
    if issubclass(top, FrameABC):
        new_node = _unroll_frame(top, G, depths)
    elif issubclass(top, Macro):
        new_node = _unroll_macro(top, G)
    else:
        raise NotImplementedError(f"{top!r}")

    return new_node


def _unroll_frame(frame_class: type[FrameABC], G: nx.classes.MultiDiGraph, depths: dict) -> int:
    """Adds a frame node and recursively unrolls its successors under it."""
    node_id = Node()
    G.add_node(node_id)

    frame_instance = frame_class()
    G.nodes[node_id]['_type'] = FRAME
    G.nodes[node_id]['_selement'] = frame_instance
    for f in frame_instance.successors:
        new_node_id = _recursive_unroll(f, G, depths)
        G.add_edge(node_id, new_node_id, _type=SYNTAX)  # Checkout test/paranoia/networkx

    return node_id


def _unroll_macro(macro_class: type[Macro], G: nx.classes.MultiDiGraph) -> int:
    """Adds a macro node with a fresh instance of each of its parameters."""
    node_id = Node()
    G.add_node(node_id)

    macro_instance = macro_class()
    if isinstance(macro_instance, MacroAlternative):
        _draw_form(macro_instance, macro_instance.ALTERNATIVES)
    G.nodes[node_id]['_type'] = MACRO
    G.nodes[node_id]['_selement'] = macro_instance
    _add_parameters(G, node_id)

    return node_id


def _draw_form(alternative: MacroAlternative, forms: Sequence[type[Macro]]) -> None:
    """Draws the form of an alternative of macros, and of any nested one."""
    alternative.form = rrandom.choice(forms)()
    if isinstance(alternative.form, MacroAlternative):
        _draw_form(alternative.form, alternative.form.ALTERNATIVES)


def _add_parameters(G: nx.classes.MultiDiGraph, node: int) -> None:
    """Adds to a macro node a fresh instance of each of its parameters."""
    for k, p in G.nodes[node]['_selement'].parameter_types.items():
        G.nodes[node][k] = p()
        if isinstance(G.nodes[node][k], ParameterSharedABC):
            G.nodes[node][k].bind(G)
