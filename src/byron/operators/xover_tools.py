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

"""Helpers shared by the crossovers of `macro_bunch_xovers` and `frame_xovers`.

They copy subtrees of the syntactic tree, i.e., they follow `SYNTAX`
edges only, between genomes or inside one: a copied subtree gets fresh
nodes, numbered in preorder, so its phenotype keeps the order of the donor.
Its structural parameters are rebuilt, and keep their targets inside the
copied part; the trees that its global references need can be copied as
well. Then every reference whose target is missing, or is no longer a legal
one, gets a new target through the `mutate` of its parameter. The global
references and the frame parameters use some of them too, in
`byron/grammar/parameter_structural_global.py`.

The module exports nothing: its names are private to Byron.
"""

# NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
from __future__ import annotations

__all__ = []

from collections.abc import Sequence
from copy import deepcopy
from typing import Any

import networkx as nx

from byron.classes.frame import FrameAlternative
from byron.classes.macro import MacroAlternative
from byron.classes.node import NODE_ZERO, Node
from byron.classes.node_reference import NodeReference
from byron.classes.node_view import NodeView
from byron.classes.parameter import (
    ParameterABC,
    ParameterAlternative,
    ParameterFrameABC,
    ParameterGlobalReferenceABC,
    ParameterLocalReferenceABC,
    ParameterSharedABC,
    ParameterStructuralABC,
)
from byron.classes.selement import SElement
from byron.global_symbols import ATTRIBUTE_PROVIDERS, PARANOIA_VALUE_ERROR, SYNTAX
from byron.operators.graph_tools import initialize_subtree, unroll_selement
from byron.randy import rrandom
from byron.tools.graph import get_node_parameters, get_predecessor, get_successors, get_syntactic_tree, remove_nodes
from byron.tools.selector import select_nodes
from byron.user_messages import ByronOperatorFailure

# =[ THE SYNTACTIC TREE ]=====================================================


def _children(G: nx.MultiDiGraph, node: int) -> list[int]:
    """The children of a node in the syntactic tree, in phenotype order.

    The phenotype lists the children in the order of the edges (see
    `get_syntactic_tree` and `set_successors_order`).
    """
    return list(get_successors(NodeReference(G, node)))


def _subtree(G: nx.MultiDiGraph, root: int) -> list[int]:
    """The nodes of a subtree of the syntactic tree, in preorder.

    Only `SYNTAX` edges are followed, never the `LINK` edges of the
    structural parameters.
    """
    return list(select_nodes(G, within=root, include_zero=True))


def _root(G: nx.MultiDiGraph, node: int) -> int:
    """The tree under `NODE_ZERO` that holds a node, as its root."""
    while (parent := get_predecessor(NodeReference(G, node))) != NODE_ZERO:
        node = parent
    return node


def _context(G: nx.MultiDiGraph, node: int, limit_context: int | None) -> tuple[type, ...]:
    """The last `limit_context` classes of the TypePath of a node.

    The TypePath runs from `MacroZero` to the node itself; with
    `limit_context` 0 or `None` the whole TypePath is returned.
    """
    typepath = NodeView(NodeReference(G, node)).typepath
    return typepath[-limit_context:] if limit_context else typepath


def _clone_ids(G: nx.MultiDiGraph, clone: nx.MultiDiGraph) -> dict[int, int]:
    """Maps the nodes of a genome to those of its clone.

    `Individual.clone` gives the nodes new ids, but keeps their order (see
    `Node.reset_labels`), so the nodes correspond by position.
    """
    assert len(G) == len(clone) and all(
        type(G.nodes[a]['_selement']) is type(clone.nodes[b]['_selement']) for a, b in zip(G.nodes, clone.nodes)
    ), f"{PARANOIA_VALUE_ERROR}: the clone does not match its genome"
    return dict(zip(G.nodes, clone.nodes))


# =[ COPIES ]=================================================================


def _copy_subtrees(
    G2: nx.MultiDiGraph,
    roots: Sequence[int],
    G1: nx.MultiDiGraph,
    *,
    copy_packed: bool = True,
    copies: dict[int, int] | None = None,
) -> list[int]:
    """Copies some subtrees of `G2` into `G1`, and returns their new roots.

    New nodes are created in preorder, and the children of each node are
    linked in the order of the donor, which is the order of the phenotype.
    Elements and plain parameters are copied; structural parameters, and
    those that are the form of an alternative, are rebuilt, fastened to the
    new nodes, and point to the copy of their target if it was copied too,
    otherwise they are left unset. Derived tags, such
    as `_path`, are not copied. The new roots are not linked to any node.

    With `copy_packed`, the packed tree of a frame parameter of the copy is
    copied too, recursively, hung from node zero of `G1`, and the parameter
    points to it; each tree is copied once, so frame parameters that share a
    tree in `G2` share its copy in `G1`.

    Parameters
    ----------
    G2 : nx.MultiDiGraph
        The donor genome.
    roots : Sequence[int]
        The roots of the subtrees to copy, in `G2`.
    G1 : nx.MultiDiGraph
        The genome that receives the copies; it may be `G2` itself.
    copy_packed : bool
        Whether to copy the packed trees of the frame parameters, which are
        otherwise left unset. Off when copying inside one genome, where the
        copy may share the trees of the original (see `_copy_packed_tree`).
    copies : dict[int, int] | None
        The trees of `G2` already copied into `G1`, as donor root to new
        root; it is updated with the packed trees copied here, so that
        several calls can share them.
    """
    old_nodes = [n for r in roots for n in _subtree(G2, r)]
    mapping = {old: Node() for old in old_nodes}
    references = list()
    for old in old_nodes:
        new = mapping[old]
        G1.add_node(new)
        for key, value in G2.nodes[old].items():
            if key == '_selement':
                G1.nodes[new][key] = value.__class__()
                if isinstance(value, MacroAlternative):
                    G1.nodes[new][key].form_path = value.form_path
            elif isinstance(value, (ParameterStructuralABC, ParameterAlternative)):
                # NOTE[GX]: an alternative is fastened too, as its form may be
                # a reference; only a reference has a target, while the value
                # of another form may equal a node by chance (25-dec-2026)
                param = value.unfastened_copy()
                G1.nodes[new][key] = param
                references.append((new, param, None if value.reference is None else value.value))
            elif isinstance(value, ParameterSharedABC):
                G1.nodes[new][key] = value.__class__()
                G1.nodes[new][key].bind(G1)
                if G1.nodes[new][key].is_owner:  # the first in G1: the donor's value
                    # NOTE[GX]: fix, only the value was copied, so the sigma of
                    # a shared float, the symbols of a shared array and the
                    # form of a shared alternative were lost (25-dec-2026)
                    G1.nodes[new][key].from_json(value.to_json())
            elif key == '_type' or isinstance(value, ParameterABC):
                G1.nodes[new][key] = deepcopy(value)
    for old in old_nodes:
        for child in _children(G2, old):
            G1.add_edge(mapping[old], mapping[child], _type=SYNTAX)
    for node, param, target in references:
        param.fasten(NodeReference(G1, node))
        if target in mapping:
            param.value = mapping[target]
    if copy_packed:
        copies = dict() if copies is None else copies
        for node, param, target in references:
            if not isinstance(param, ParameterFrameABC) or target is None or target in mapping:
                continue
            if target not in copies:
                # a packed tree never reaches its own frame parameter, so the
                # recursion ends
                (copies[target],) = _copy_subtrees(G2, [target], G1, copies=copies)
                G1.add_edge(NODE_ZERO, copies[target], _type=SYNTAX)
            param.value = copies[target]
    return [mapping[r] for r in roots]


def _copy_global_targets(
    donor: nx.MultiDiGraph, old: list[int], G: nx.MultiDiGraph, new: list[int], copies: dict[int, int]
) -> None:
    """Copies the trees that the global references of copied macros need.

    `new` are the copies in `G` of the macros `old` of `donor`. A global
    reference of a copy whose target was not copied with it points, in the
    donor, either into the body, the tree of the top frame, which cannot be
    copied, or into another tree hung from node zero, such as a procedure.
    That tree is copied under node zero of `G`, once, and the reference
    points to the copy of its target; references into the body are left
    unset, for `_repair_references`.

    Parameters
    ----------
    donor : nx.MultiDiGraph
        The genome the macros come from.
    old : list[int]
        The copied macros, in `donor`.
    G : nx.MultiDiGraph
        The genome that received the copies.
    new : list[int]
        The copies, in `G`, in the order of `old`.
    copies : dict[int, int]
        The trees of `donor` already copied into `G`, as donor root to new
        root; it is updated with the trees copied here.
    """
    for old_node, new_node in zip(old, new):
        for key, donor_param in donor.nodes[old_node].items():
            if not _is_global_reference(donor_param) or donor_param.value is None:
                continue
            param = G.nodes[new_node][key]
            if param.value is not None:  # its target was copied too
                continue
            root = _root(donor, donor_param.value)
            if type(donor.nodes[root]['_selement']) is donor.graph['top_frame']:
                continue
            if root not in copies:
                (copies[root],) = _copy_subtrees(donor, [root], G, copies=copies)
                G.add_edge(NODE_ZERO, copies[root], _type=SYNTAX)
            param.value = _subtree(G, copies[root])[_subtree(donor, root).index(donor_param.value)]


# =[ REFERENCES ]=============================================================


# NOTE[GX]: the kinds of references are told by their ABCs, no longer by
# their attributes (22-dec-2026)
def _is_local_reference(param: Any) -> bool:
    """Tells whether a node attribute is a local reference, or has its form."""
    return isinstance(param, ParameterABC) and isinstance(param.reference, ParameterLocalReferenceABC)


def _is_global_reference(param: Any) -> bool:
    """Tells whether a node attribute is a global reference, or has its form."""
    return isinstance(param, ParameterABC) and isinstance(param.reference, ParameterGlobalReferenceABC)


def _has_legal_target(param: ParameterStructuralABC) -> bool:
    """Tells whether a structural parameter points to a legal target."""
    target = param.value
    if target is None or target not in param.graph:
        return False
    # NOTE[GX]: branch on the ABCs, not on the attributes (22-dec-2026)
    if isinstance(param, ParameterLocalReferenceABC):
        return target in param.potential_targets
    if isinstance(param, (ParameterGlobalReferenceABC, ParameterFrameABC)):
        return target in param.get_potential_targets(get_syntactic_tree(param.graph))
    return True


def _repair_references(G: nx.MultiDiGraph) -> None:
    """Gives a new target to every reference without a legal one.

    After a splice, a reference may have lost its target (removed, or not
    copied), or point to a node that is no longer legal (e.g., no longer a
    sibling). Such references are mutated, which picks a new legal target;
    a global reference may create a new frame for it. A reference that is the
    form of an alternative is mutated alone, so the form stays.

    Raises
    ------
    ByronOperatorFailure
        If a reference has no legal target.
    """
    G.graph[ATTRIBUTE_PROVIDERS] = set()  # the node tags are stale
    references = [(n, p.reference) for n, p in get_node_parameters(G) if p.reference is not None]
    for node, param in references:
        # a global reference may have removed a detached component
        if node in G and not _has_legal_target(param):
            param.mutate(1.0)


# =[ ALTERNATIVES ]===========================================================


def _macro_alternatives(G: nx.MultiDiGraph, node: int) -> list[MacroAlternative]:
    """Lists the alternatives of macros of a node that can change form.

    They are the element of the node and the alternatives nested in its
    current form, if they have at least another form.
    """
    selement = G.nodes[node]['_selement']
    if not isinstance(selement, MacroAlternative):
        return []
    return [
        f
        for f in selement.faces
        if isinstance(f, MacroAlternative) and any(a is not type(f.form) for a in f.ALTERNATIVES)
    ]


def _other_frame_forms(G: nx.MultiDiGraph, node: int) -> list[type[SElement]]:
    """Lists the forms a node could take instead of its current one.

    The result is empty if the node is not an alternative of frames, or if
    it has a single form.
    """
    selement = G.nodes[node]['_selement']
    if not isinstance(selement, FrameAlternative):
        return []
    (child,) = _children(G, node)
    return [a for a in type(selement).ALTERNATIVES if a is not type(G.nodes[child]['_selement'])]


def _change_frame_form(G: nx.MultiDiGraph, node: int) -> None:
    """Gives another form to an alternative of frames.

    The subtree of the current form is replaced by a new random one of a form
    drawn uniformly among the others. It is nested in the same frames, as
    far as `DEPTH_LIMIT` is concerned. The references into the old subtree
    are left without a target, for `_repair_references`.

    Raises
    ------
    ByronOperatorFailure
        If there is no other form, or if the new subtree would be nested too
        deep.
    """
    options = _other_frame_forms(G, node)
    if not options:
        raise ByronOperatorFailure("No other form for an alternative of frames")

    # the frames from the node up to the root of its tree, both included,
    # enclose the new subtree
    depths = dict()
    ancestor = node
    while ancestor != NODE_ZERO:
        frame = type(G.nodes[ancestor]['_selement'])
        if frame.DEPTH_LIMIT is not None:
            depths[frame] = depths.get(frame, 0) + 1
        ancestor = get_predecessor(NodeReference(G, ancestor))

    (child,) = _children(G, node)
    remove_nodes(G, _subtree(G, child))
    new_child = unroll_selement(rrandom.choice(options), G, depths)
    G.add_edge(node, new_child.node, _type=SYNTAX)
    initialize_subtree(new_child)
