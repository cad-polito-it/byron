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
# v1 / June 2026 / Angione (FA)
# v2 / December 2026 / Claude Code (CC)

"""Recombination operators: offspring that mix two parents.

The structural crossovers splice subtrees of the structure tree, i.e., they
follow `FRAMEWORK` edges only. A copied subtree gets fresh nodes, numbered in
preorder, so its phenotype keeps the order of the donor; its structural
parameters are rebuilt, and keep their targets inside the copied part. Then
every reference of the offspring whose target is missing, or is no longer a
legal one, gets a new target through the `mutate` of its parameter.

`swap_selement` changes no structure: two macros with the same TypePath
exchange their parameters, and copy the procedures they call.
"""

# NOTE: not sorted on purpose. `byron.sys.get_operators()` lists operators in
# import order, and that order drives the random choices of the EAs: sorting
# would change the individuals generated from a given seed.
__all__ = [  # noqa: RUF022
    'parameter_uniform_crossover',
    'bunch_onepoint_crossover',
    'subtree_crossover',
    'swap_selement',
]

from collections.abc import Sequence
from copy import deepcopy
from typing import Any

import networkx as nx

from byron.classes import *
from byron.classes.frame import FrameBunch, MacroBunch
from byron.classes.node import NODE_ZERO
from byron.global_symbols import *
from byron.global_symbols import PARANOIA_SYSTEM_ERROR
from byron.operators.ea_tools import group_parameters_on_macro
from byron.randy import rrandom
from byron.registry import *
from byron.tools.graph import *
from byron.user_messages import *


@genetic_operator(num_parents=2)
def parameter_uniform_crossover(parent1: Individual, parent2: Individual, strength: float = 1.0) -> list[Individual]:
    """Uniform crossover of parameters between two individuals.

    The offspring is a clone of `parent1`. Each of its parameters takes,
    with probability `strength / 2`, the value of a parameter of the same
    type in a macro of the same type of `parent2`: with the default strength,
    a classic uniform crossover. Structural parameters are left to the
    structural crossovers, and shared parameters have the same value in
    every individual.

    Parameters
    ----------
    parent1 : Individual
        The parent that gives the structure.
    parent2 : Individual
        The parent that gives some values.
    strength : float
        Twice the probability of taking each value from `parent2`.

    Returns
    -------
    list[Individual]
        A list containing one offspring individual.

    Raises
    ------
    ByronOperatorFailure
        If no value changed.
    """
    # NOTE[CC]: fix M4 and L25, copy through the setters, skip structural and
    # shared parameters, count only real changes (15-dec-2026)
    offspring = parent1.clone
    G = offspring.genome
    donors = group_parameters_on_macro([parent2])
    probability = strength / 2

    changed = False
    for node in G.nodes:
        pool = donors.get(type(G.nodes[node]['_selement']), dict()).get(parent2)
        if not pool:
            continue
        for key, param in list(G.nodes[node].items()):
            if key.startswith('_') or not isinstance(param, ParameterABC):
                continue
            if isinstance(param, (ParameterStructuralABC, ParameterSharedABC)):
                continue
            if rrandom.random_float(0, 1) < probability:
                compatible = [p for p in pool if type(p) is type(param)]
                if compatible:
                    changed |= _copy_value(param, rrandom.choice(compatible))

    if not changed:
        raise ByronOperatorFailure("No parameter changed")
    return [offspring]


@genetic_operator(num_parents=2)
def bunch_onepoint_crossover(parent1: Individual, parent2: Individual, strength: float = 1.0) -> list[Individual]:
    """One-point crossover of two bunches of the same type.

    The offspring is a clone of `parent1` in which a bunch keeps its first
    children, and takes the last children of a bunch of the same type of
    `parent2`. The two cut points are drawn uniformly among those that
    respect the size of the bunch, and that change it: the offspring is
    neither `parent1`, nor `parent1` with the whole bunch of `parent2`.

    Parameters
    ----------
    parent1 : Individual
        The parent that gives the structure and the head of the bunch.
    parent2 : Individual
        The parent that gives the tail of the bunch.
    strength : float
        Unused, kept for API consistency.

    Returns
    -------
    list[Individual]
        A list containing one offspring individual.

    Raises
    ------
    ByronOperatorFailure
        If the parents share no bunch type, if no cut respects the size of
        the bunch, if the new tail equals the old one, or if a reference
        cannot get a new target.
    """
    # NOTE[CC]: fix C1, splice the structure tree only, choose the cuts among
    # the legal ones, and repair the references (15-dec-2026)
    offspring = parent1.clone
    G1 = offspring.genome
    G2 = parent2.genome

    bunches1 = _nodes_by_type(G1, _is_bunch)
    bunches2 = _nodes_by_type(G2, _is_bunch)
    common_types = [t for t in bunches1 if t in bunches2]  # in the order of parent1
    if not common_types:
        raise ByronOperatorFailure("No common bunch types between parents")
    bunch_type = rrandom.choice(common_types)
    node1 = rrandom.choice(bunches1[bunch_type])
    node2 = rrandom.choice(bunches2[bunch_type])
    children1 = _children(G1, node1)
    children2 = _children(G2, node2)

    # offspring = children1[:cut1] + children2[cut2:], within the size
    cut1, cut2 = _draw_cuts(len(children1), len(children2), bunch_type.SIZE[0], bunch_type.SIZE[1] - 1)
    old_tail, new_tail = children1[cut1:], children2[cut2:]
    if _content(G1, old_tail) == _content(G2, new_tail):
        raise ByronOperatorFailure("The new tail of the bunch equals the old one")

    remove_nodes(G1, [n for c in old_tail for n in _subtree(G1, c)])  # NOTE[CC]: fix M21 (18-dec-2026)
    new_children = _copy_subtrees(G2, new_tail, G1)
    for child in new_children:
        G1.add_edge(node1, child, _type=FRAMEWORK)
    set_successors_order(NodeReference(G1, node1), children1[:cut1] + new_children)
    _repair_references(G1)
    return [offspring]


@genetic_operator(num_parents=2)
def subtree_crossover(parent1: Individual, parent2: Individual, strength: float = 1.0) -> list[Individual]:
    """Subtree crossover between two individuals.

    The offspring is a clone of `parent1` in which the subtree of a frame is
    replaced, in the same position, by the subtree of a frame of the same
    type of `parent2`. Bunches are left to `bunch_onepoint_crossover`, and
    the top frame is never chosen, since replacing it would just copy
    `parent2`.

    Parameters
    ----------
    parent1 : Individual
        The parent that gives the structure.
    parent2 : Individual
        The parent that gives the new subtree.
    strength : float
        Unused, kept for API consistency.

    Returns
    -------
    list[Individual]
        A list containing one offspring individual.

    Raises
    ------
    ByronOperatorFailure
        If the parents share no frame type, if the two subtrees are
        identical, or if a reference cannot get a new target.
    """
    # NOTE[CC]: fix C1, splice the structure tree only, keep the position of the
    # subtree, skip the top frame, and repair the references (15-dec-2026)
    offspring = parent1.clone
    G1 = offspring.genome
    G2 = parent2.genome

    frames1 = _nodes_by_type(G1, _is_inner_frame)
    frames2 = _nodes_by_type(G2, _is_inner_frame)
    common_types = [t for t in frames1 if t in frames2]  # in the order of parent1
    if not common_types:
        raise ByronOperatorFailure("No common frame types between parents")
    frame_type = rrandom.choice(common_types)
    node1 = rrandom.choice(frames1[frame_type])
    node2 = rrandom.choice(frames2[frame_type])
    if _content(G1, [node1]) == _content(G2, [node2]):
        raise ByronOperatorFailure("The two subtrees are identical")

    parent = get_predecessor(NodeReference(G1, node1))
    siblings = _children(G1, parent)
    position = siblings.index(node1)
    # NOTE[CC]: the references to the old root, e.g., of frame parameters, reach
    # the new root, instead of getting a new random target (17-dec-2026)
    referrers = [(u, k) for u, _, k, t in G1.in_edges(node1, keys=True, data='_type') if t == LINK]
    remove_nodes(G1, _subtree(G1, node1))  # NOTE[CC]: fix M21 (18-dec-2026)
    (new_root,) = _copy_subtrees(G2, [node2], G1)
    G1.add_edge(parent, new_root, _type=FRAMEWORK)
    for u, k in referrers:
        if u in G1:
            (param,) = [p for p in G1.nodes[u].values() if isinstance(p, ParameterStructuralABC) and p.key == k]
            param.value = new_root

    # NOTE[CC]: the phenotype follows the order of the edges, so the new
    # subtree takes the place of the old one without renumbering the
    # following siblings (18-dec-2026)
    set_successors_order(NodeReference(G1, parent), siblings[:position] + [new_root] + siblings[position + 1 :])
    _repair_references(G1)
    return [offspring]


@genetic_operator(num_parents=2)
def swap_selement(parent1: Individual, parent2: Individual, strength: float = 1.0) -> list[Individual]:
    """Swap of two macros with the same TypePath between two individuals.

    The two offspring are clones of the parents in which a macro of the
    first and a macro of the second, with exactly the same TypePath from
    `NODE_ZERO`, exchange their parameters. Since the TypePath ends with the
    type of the macro, the two macros have the same type: each one stays in
    its place, so the references to it now reach the other's content.

    The references of a swapped macro follow it. A local reference keeps the
    offset of its target among the siblings. A global reference whose target
    lies in another tree under `NODE_ZERO` (e.g., a called procedure), and
    not in the tree of the top frame, takes a copy of that tree in the other
    offspring, and points to the copy of its target. Any other reference,
    and any reference without a legal target afterward, gets a new one.

    Parameters
    ----------
    parent1 : Individual
        The first parent.
    parent2 : Individual
        The second parent.
    strength : float
        Unused, kept for API consistency.

    Returns
    -------
    list[Individual]
        A list containing the two offspring individuals.

    Raises
    ------
    ByronOperatorFailure
        If the parents share no TypePath of a macro with parameters, if the
        two macros are identical, or if a reference cannot get a new target.
    """
    offspring1, offspring2 = parent1.clone, parent2.clone
    G1 = offspring1.genome
    G2 = offspring2.genome

    macros1 = _macros_by_typepath(G1)
    macros2 = _macros_by_typepath(G2)
    common_paths = [p for p in macros1 if p in macros2]  # in the order of parent1
    if not common_paths:
        raise ByronOperatorFailure("No common TypePath of a macro between parents")
    typepath = rrandom.choice(common_paths)
    node1 = rrandom.choice(macros1[typepath])
    node2 = rrandom.choice(macros2[typepath])

    # read both macros before changing either; repair only at the end, since
    # a global reference may add or remove trees when it gets a new target
    genes1 = _take_parameters(G1, node1)
    genes2 = _take_parameters(G2, node2)
    if _describe_genes(G1, genes1) == _describe_genes(G2, genes2):
        raise ByronOperatorFailure("The two macros are identical")
    _give_parameters(G1, node1, genes2, G2)
    _give_parameters(G2, node2, genes1, G1)
    _repair_references(G1)
    _repair_references(G2)
    return [offspring1, offspring2]


# =[ PRIVATE FUNCTIONS ]======================================================


def _is_bunch(G: nx.MultiDiGraph, node: int) -> bool:
    """Tells whether a node is a bunch of macros or frames."""
    return isinstance(G.nodes[node]['_selement'], (MacroBunch, FrameBunch))


def _is_inner_frame(G: nx.MultiDiGraph, node: int) -> bool:
    """Tells whether a node is a frame, other than a bunch or the top frame."""
    selement = G.nodes[node]['_selement']
    if node == NODE_ZERO or not isinstance(selement, FrameABC) or isinstance(selement, (MacroBunch, FrameBunch)):
        return False
    is_top = get_predecessor(NodeReference(G, node)) == NODE_ZERO and type(selement) is G.graph['top_frame']
    return not is_top


def _nodes_by_type(G: nx.MultiDiGraph, accept: Any) -> dict[type, list[int]]:
    """Maps the type of each accepted node to the list of its nodes.

    Types appear in the order of the nodes, never in the order of a set:
    classes hash by their ids, strings whose hashes Python randomizes in
    each process, so that order would differ between processes.
    """
    nodes: dict[type, list[int]] = dict()
    for node in G.nodes:
        if accept(G, node):
            nodes.setdefault(type(G.nodes[node]['_selement']), list()).append(node)
    return nodes


def _children(G: nx.MultiDiGraph, node: int) -> list[int]:
    """The children of a node in the structure tree, in phenotype order.

    The phenotype lists the children in the order of the edges (see
    `get_structure` and `set_successors_order`).
    """
    return list(get_successors(NodeReference(G, node)))  # NOTE[CC]: fix H5 (18-dec-2026)


def _subtree(G: nx.MultiDiGraph, root: int) -> list[int]:
    """The nodes of a subtree of the structure tree, in preorder.

    Only `FRAMEWORK` edges are followed, never the `LINK` edges of the
    structural parameters.
    """
    nodes, stack = list(), [root]
    while stack:
        node = stack.pop()
        nodes.append(node)
        stack.extend(reversed(_children(G, node)))
    return nodes


def _content(G: nx.MultiDiGraph, roots: Sequence[int]) -> list[tuple]:
    """What some subtrees hold, to tell whether two lists are identical.

    For each node, in preorder: its type, its number of children, and its
    parameters; a reference is described by the position of its target among
    the nodes, or as external. A frame parameter whose packed tree is not
    among the nodes is described by the content of that tree, which a copy
    takes along (see `_copy_subtrees`).
    """
    nodes = [n for r in roots for n in _subtree(G, r)]
    position = {n: i for i, n in enumerate(nodes)}
    content = list()
    for node in nodes:
        parameters = list()
        for key, param in sorted((k, p) for k, p in G.nodes[node].items() if isinstance(p, ParameterABC)):
            # NOTE[CC]: fix M19, the packed tree is part of what the macro
            # holds, since it is copied with it (18-dec-2026)
            if isinstance(param, ParameterFrameABC) and param.value is not None and param.value not in position:
                parameters.append((key, ('packed', _content(G, [param.value]))))
            elif isinstance(param, ParameterStructuralABC):
                parameters.append((key, position.get(param.value, 'external')))
            else:
                parameters.append((key, repr(param.value)))
        content.append((type(G.nodes[node]['_selement']), len(_children(G, node)), parameters))
    return content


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
    Elements and plain parameters are copied; structural parameters are
    rebuilt, fastened to the new nodes, and point to the copy of their target
    if it was copied too, otherwise they are left unset. Derived tags, such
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
            elif isinstance(value, ParameterStructuralABC):
                # a deep copy would also copy the whole donor genome
                param = value.__class__()
                G1.nodes[new][key] = param
                references.append((new, param, value.value))
            elif isinstance(value, ParameterSharedABC):
                # NOTE[CC]: fix H3, share the value of G1 (17-dec-2026)
                G1.nodes[new][key] = value.__class__()
                G1.nodes[new][key].bind(G1)
                if G1.nodes[new][key].is_owner:  # the first in G1: the donor's value
                    G1.nodes[new][key].value = deepcopy(value.value)
            elif key == '_type' or isinstance(value, ParameterABC):
                G1.nodes[new][key] = deepcopy(value)
    for old in old_nodes:
        for child in _children(G2, old):
            G1.add_edge(mapping[old], mapping[child], _type=FRAMEWORK)
    for node, param, target in references:
        param.fasten(NodeReference(G1, node))
        if target in mapping:
            param.value = mapping[target]
    # NOTE[CC]: fix M19, a frame parameter takes its packed tree along, instead
    # of getting a new random one from _repair_references (18-dec-2026)
    if copy_packed:
        copies = dict() if copies is None else copies
        for node, param, target in references:
            if not isinstance(param, ParameterFrameABC) or target is None or target in mapping:
                continue
            if target not in copies:
                # a packed tree never reaches its own frame parameter, so the
                # recursion ends
                (copies[target],) = _copy_subtrees(G2, [target], G1, copies=copies)
                G1.add_edge(NODE_ZERO, copies[target], _type=FRAMEWORK)
            param.value = copies[target]
    return [mapping[r] for r in roots]


def _has_legal_target(param: ParameterStructuralABC) -> bool:
    """Tells whether a structural parameter points to a legal target."""
    target = param.value
    if target is None or target not in param.graph:
        return False
    if hasattr(param, 'potential_targets'):  # local references
        return target in param.potential_targets
    if hasattr(param, 'get_potential_targets'):  # global references
        return target in param.get_potential_targets(get_structure(param.graph))
    return True


def _repair_references(G: nx.MultiDiGraph) -> None:
    """Gives a new target to every reference without a legal one.

    After a splice, a reference may have lost its target (removed, or not
    copied), or point to a node that is no longer legal (e.g., no longer a
    sibling). Such references are mutated, which picks a new legal target;
    a global reference may create a new frame for it.

    Raises
    ------
    ByronOperatorFailure
        If a reference has no legal target.
    """
    G.graph[ATTRIBUTE_PROVIDERS] = set()  # the node tags are stale
    references = [(n, p) for n, p in get_node_parameters(G) if isinstance(p, ParameterStructuralABC)]
    for node, param in references:
        # a global reference may have removed a detached component
        if node in G and not _has_legal_target(param):
            param.mutate(1.0)


def _copy_value(param: ParameterABC, donor: ParameterABC) -> bool:
    """Copies the value of a parameter into another, through its setter.

    An array parameter also takes the list of symbols of the donor, so that
    its next partial mutation starts from the new value.

    Returns
    -------
    bool
        Whether the value changed.
    """
    if param.value == donor.value:
        return False
    if isinstance(param, ParameterArrayABC):
        param._raw_value = deepcopy(donor._raw_value)
    param.value = deepcopy(donor.value)
    return True


def _is_swappable(param: Any) -> bool:
    """Tells whether a node attribute is a parameter that a swap exchanges.

    Shared parameters have the same value in every individual.
    """
    return isinstance(param, ParameterABC) and not isinstance(param, ParameterSharedABC)


def _macros_by_typepath(G: nx.MultiDiGraph) -> dict[tuple[type, ...], list[int]]:
    """Maps each TypePath to the macros with parameters that have it.

    The TypePath of a node lists the types of the elements from `NODE_ZERO`
    down to the node itself, as the `_typepath` tag does. Macros without
    swappable parameters are skipped, since swapping them changes nothing.
    TypePaths appear in the preorder of the structure tree, never in the
    order of a set (see `_nodes_by_type`).
    """
    macros: dict[tuple[type, ...], list[int]] = dict()
    stack: list[tuple[int, tuple[type, ...]]] = [(NODE_ZERO, ())]
    while stack:
        node, path = stack.pop()
        path = path + (type(G.nodes[node]['_selement']),)
        is_macro = node != NODE_ZERO and G.nodes[node]['_type'] == MACRO
        if is_macro and any(_is_swappable(p) for p in G.nodes[node].values()):
            macros.setdefault(path, list()).append(node)
        stack.extend((child, path) for child in reversed(_children(G, node)))
    return macros


def _root(G: nx.MultiDiGraph, node: int) -> int:
    """The tree under `NODE_ZERO` that holds a node, as its root."""
    while (parent := get_predecessor(NodeReference(G, node))) != NODE_ZERO:
        node = parent
    return node


def _take_parameters(G: nx.MultiDiGraph, node: int) -> list[tuple[str, Any, tuple]]:
    """The parameters of a macro, ready to be given to another macro.

    Each item is `(key, parameter, link)`. A plain parameter is copied, and
    has an empty link. A structural parameter is given by its class, and its
    link tells how to find its new target: `('offset', k)` for a local
    reference, whose target is `k` siblings after the macro; `('copy', root,
    i)` for a global reference whose target is the `i`-th node, in preorder,
    of another tree than the one of the macro and of the top frame; an empty
    link when the target is to be chosen anew.
    """
    genes = list()
    for key, param in G.nodes[node].items():
        if not _is_swappable(param):
            continue
        if not isinstance(param, ParameterStructuralABC):
            genes.append((key, deepcopy(param), ()))
            continue
        link, target = (), param.value
        if target is not None and hasattr(type(param), 'potential_targets'):  # local references
            siblings = _children(G, get_predecessor(NodeReference(G, node)))
            if target in siblings:
                link = ('offset', siblings.index(target) - siblings.index(node))
        elif target is not None:  # global references
            root = _root(G, target)
            is_top = type(G.nodes[root]['_selement']) is G.graph['top_frame']
            if root != _root(G, node) and not is_top:
                link = ('copy', root, _subtree(G, root).index(target))
        genes.append((key, type(param), link))
    return genes


def _describe_genes(G: nx.MultiDiGraph, genes: list[tuple[str, Any, tuple]]) -> list[tuple]:
    """What the parameters taken from a macro hold, to compare two macros.

    `_content` would describe every reference as external. Here a plain
    parameter is described by its value, a local reference by its offset, a
    global reference to be copied by the content of the tree and the position
    of its target; any other reference is described only by its key, since
    it will get a new target anyway.
    """
    description = list()
    for key, gene, link in genes:
        if isinstance(gene, ParameterABC):
            description.append((key, repr(gene.value)))
        elif link and link[0] == 'copy':
            description.append((key, _content(G, [link[1]]), link[2]))
        else:
            description.append((key, link))
    return description


def _give_parameters(
    G: nx.MultiDiGraph, node: int, genes: list[tuple[str, Any, tuple]], donor: nx.MultiDiGraph
) -> None:
    """Gives to a macro of `G` the parameters taken from a macro of `donor`.

    The old references of the macro are cut. The trees that the new global
    references need are copied from `donor` under `NODE_ZERO` of `G`, once
    each. A reference whose target cannot be found is left unset, for
    `_repair_references`.
    """
    for param in G.nodes[node].values():
        if _is_swappable(param) and isinstance(param, ParameterStructuralABC):
            param.value = None  # removes the LINK edge
    copies: dict[int, int] = dict()
    for key, gene, link in genes:
        param = gene() if isinstance(gene, type) else gene
        G.nodes[node][key] = param
        if not isinstance(param, ParameterStructuralABC):
            continue
        param.fasten(NodeReference(G, node))
        if link and link[0] == 'offset':
            siblings = _children(G, get_predecessor(NodeReference(G, node)))
            position = siblings.index(node) + link[1]
            if 0 <= position < len(siblings):
                param.value = siblings[position]
        elif link and link[0] == 'copy':
            _, root, index = link
            if root not in copies:
                # NOTE[CC]: fix M19, the packed trees nested in the copy are
                # copied once, with those of the other genes (18-dec-2026)
                (copies[root],) = _copy_subtrees(donor, [root], G, copies=copies)
                G.add_edge(NODE_ZERO, copies[root], _type=FRAMEWORK)
            param.value = _subtree(G, copies[root])[index]


def _draw_cuts(length1: int, length2: int, size_min: int, size_max: int) -> tuple[int, int]:
    """Draws the cut points of a one-point crossover of two lists.

    The result keeps `cut1` items of the first list and the items of the
    second from `cut2` on. The cuts are drawn uniformly among those that give
    a length between `size_min` and `size_max`, both included, except the two
    that would give one of the parents: the whole first list, or the whole
    second one.

    Raises
    ------
    ByronOperatorFailure
        If no cut is possible.
    """
    choices = list()  # (cut1, first cut2, number of cut2)
    for cut1 in range(length1 + 1):
        first = max(0, length2 + cut1 - size_max, 1 if cut1 == 0 else 0)
        last = min(length2, length2 + cut1 - size_min, length2 - 1 if cut1 == length1 else length2)
        if first <= last:
            choices.append((cut1, first, last - first + 1))
    total = sum(n for _, _, n in choices)
    if not total:
        raise ByronOperatorFailure("No cut respects the size of the bunch")
    k = rrandom.random_int(0, total)
    for cut1, first, n in choices:
        if k < n:
            return cut1, first + k
        k -= n
    raise AssertionError(f"{PARANOIA_SYSTEM_ERROR}: Cut not found")
