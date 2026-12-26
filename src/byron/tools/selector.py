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

"""Selects the nodes of a genome by their element, path and structure."""

# NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
from __future__ import annotations

__all__ = ['select_nodes']

from collections.abc import Callable, Iterator, Sequence
from typing import TYPE_CHECKING, Any, Literal

import networkx as nx

from byron.classes.node import NODE_ZERO
from byron.classes.node_reference import NodeReference
from byron.classes.parameter import ParameterABC
from byron.classes.selement import SElement
from byron.global_symbols import FRAME, LINK, MACRO, PARANOIA_TYPE_ERROR, PARANOIA_VALUE_ERROR, SYNTAX

if TYPE_CHECKING:
    from byron.classes.node_view import NodeView

_ORDERS = ('preorder', 'genome', 'id')


def select_nodes(
    G: nx.MultiDiGraph,
    *,
    kind: str | None = None,
    element: type | str | tuple[type | str, ...] | None = None,
    typepath: Sequence[type | str] | None = None,
    within: int | SElement | type | str | None = None,
    parameter: type[ParameterABC] | tuple[type[ParameterABC], ...] | None = None,
    min_children: int | None = None,
    max_children: int | None = None,
    growable: bool | None = None,
    shrinkable: bool | None = None,
    referenced: bool | None = None,
    depth: int | None = None,
    where: Callable[['NodeView'], bool] | None = None,
    include_zero: bool = False,
    order: Literal['preorder', 'genome', 'id'] = 'preorder',
) -> Iterator[int]:
    """Yields the nodes of a genome that pass all the given filters.

    Every filter left to `None` is ignored, so with no filter all the nodes
    are yielded, but node zero. The syntactic tree (`SYNTAX` edges) gives
    the path, the depth and the children of a node; the references (`LINK`
    edges) tell whether it is referenced. The filters on the path, the
    depth, `within` and the order `'preorder'` visit the syntactic tree, so
    they only see the nodes reachable from node zero, or from the node
    given as `within`; otherwise, all the nodes of `G` are examined. The
    nodes are yielded lazily: the genome must not change while the
    iteration goes on, so callers that modify it should first build a list.

    Parameters
    ----------
    G : nx.MultiDiGraph
        The genome of an individual.
    kind : str, optional
        Keeps the nodes of this kind, `MACRO` or `FRAME`, read from their
        `_type`; unlike the other filters on the element, it works on a
        plain genome, without elements, such as the one the command line
        rebuilds from a checkpoint.
    element : type, str or tuple of them, optional
        Keeps the nodes whose element is an instance of one of the classes,
        e.g., `Macro`, `FrameABC`, `MacroBunch` or a class made by a
        factory, or whose class has one of the names.
    typepath : Sequence of type or str, optional
        Keeps the nodes that match this partial TypePath: its elements
        appear, consecutive and in the same order, among the classes of the
        ancestors of the node, the node itself excluded (see "Absolute and
        partial TypePaths" in `docs/terminology.md`). A TypePath that starts
        with `MacroZero` is absolute. The empty TypePath matches every node.
    within : int, SElement, type or str, optional
        Keeps the nodes whose path, the node itself included, holds this
        node, this element instance, or an element of this class or with
        this name; with a node, only its subtree is visited.
    parameter : type or tuple of types, optional
        Keeps the nodes that hold at least one parameter of one of the
        types, e.g., `ParameterStructuralABC`.
    min_children, max_children : int, optional
        Keep the nodes with at least, or at most, this many children in the
        syntactic tree.
    growable : bool, optional
        If true, keeps the bunches that can take one more child; if false,
        the other nodes. The sizes of a bunch are a half-open range.
    shrinkable : bool, optional
        If true, keeps the bunches that can lose a child; if false, the
        other nodes.
    referenced : bool, optional
        If true, keeps the nodes that are the target of a reference; if
        false, the other nodes.
    depth : int, optional
        Keeps the nodes at this depth in the syntactic tree: node zero is
        at depth 0, the roots of the trees hung from it at depth 1.
    where : Callable[[NodeView], bool], optional
        Keeps the nodes for which the predicate, called on a `NodeView`,
        is true; it is called last, only on the nodes that passed all the
        other filters.
    include_zero : bool
        Whether node zero, the `MacroZero` root, may be yielded.
    order : {'preorder', 'genome', 'id'}
        The order of the nodes: `'preorder'`, a depth-first visit of the
        syntactic tree with the children in phenotype order; `'genome'`,
        the order of `G.nodes`; `'id'`, the increasing node ids. Operators
        draw random choices from these lists, so the order is part of the
        reproducibility of a run.

    Yields
    ------
    int
        The nodes that pass all the filters.

    Examples
    --------
    >>> bunches = list(select_nodes(G, element=MacroBunch, growable=True))
    >>> loops = select_nodes(G, element=Macro, typepath=('Loop', 'Body'))
    """
    assert order in _ORDERS, f"{PARANOIA_VALUE_ERROR}: invalid order {order!r}: expected one of {_ORDERS}"
    assert kind in (None, MACRO, FRAME), f"{PARANOIA_VALUE_ERROR}: invalid kind {kind!r}: expected MACRO or FRAME"
    assert element is None or isinstance(element, (type, str, tuple)), (
        f"{PARANOIA_TYPE_ERROR}: invalid element {element!r}: expected a class, a name, or a tuple of them"
    )
    elements = element if isinstance(element, tuple) else (element,) if element is not None else None
    parameters = parameter if parameter is None or isinstance(parameter, tuple) else (parameter,)
    pattern = tuple(typepath) if typepath is not None else None

    # the tests on the node alone, cheapest first; the element is read only
    # when a test needs it
    def is_selected(node: int) -> bool:
        """Tells whether the node matches the kind and the element."""
        if node == NODE_ZERO and not include_zero:
            return False
        attributes = G.nodes[node]
        if kind is not None and attributes['_type'] != kind:
            return False
        if elements is not None and not any(_is_element(attributes['_selement'], e) for e in elements):
            return False
        if parameters is not None and not any(isinstance(p, parameters) for p in attributes.values()):
            return False
        if referenced is not None and referenced != _is_referenced(G, node):
            return False
        if min_children is not None or max_children is not None or growable is not None or shrinkable is not None:
            children = sum(1 for _, _, t in G.out_edges(node, data='_type') if t == SYNTAX)
            if min_children is not None and children < min_children:
                return False
            if max_children is not None and children > max_children:
                return False
            size = (
                getattr(attributes['_selement'], 'SIZE', None)
                if growable is not None or shrinkable is not None
                else None
            )
            if growable is not None and growable != (size is not None and children + 1 < size[1]):
                return False
            if shrinkable is not None and shrinkable != (size is not None and children > size[0]):
                return False
        return True

    # the tests on the path, which only a visit of the syntactic tree gives
    def is_on_path(path: tuple[SElement, ...]) -> bool:
        """Tells whether the path matches the depth, pattern and scope."""
        if depth is not None and len(path) - 1 != depth:
            return False
        if pattern is not None and not _matches_typepath(path, pattern):
            return False
        if within is not None and not isinstance(within, int) and not _is_within(path, within):
            return False
        return True

    def passes_where(node: int) -> bool:
        """Tells whether the node satisfies the `where` predicate."""
        if where is None:
            return True
        # imported here, as `node_view` imports `tools.graph`, which imports
        # this module
        from byron.classes.node_view import NodeView

        return bool(where(NodeView(NodeReference(G, node))))

    # `bool` is an `int`, but not a node
    assert not isinstance(within, bool), f"{PARANOIA_TYPE_ERROR}: invalid within {within!r}: expected a node"
    needs_visit = order == 'preorder' or within is not None or pattern is not None or depth is not None
    if not needs_visit:
        nodes = G.nodes if order == 'genome' else sorted(G.nodes)
        yield from (n for n in nodes if is_selected(n) and passes_where(n))
        return

    root = within if isinstance(within, int) else NODE_ZERO
    assert root in G, f"{PARANOIA_VALUE_ERROR}: node {root} is not in the genome"
    keeps_path = pattern is not None or depth is not None or (within is not None and not isinstance(within, int))
    visit = (n for n, path in _preorder(G, root, keeps_path) if is_selected(n) and is_on_path(path))
    if order == 'preorder':
        yield from (n for n in visit if passes_where(n))
        return
    found = set(visit)
    nodes = G.nodes if order == 'genome' else sorted(G.nodes)
    yield from (n for n in nodes if n in found and passes_where(n))


# =[PRIVATE FUNCTIONS]=========================================================


def _children(G: nx.MultiDiGraph, node: int) -> list[int]:
    """The children of a node in the syntactic tree, in phenotype order."""
    return [v for _, v, t in G.out_edges(node, data='_type') if t == SYNTAX]


def _parent(G: nx.MultiDiGraph, node: int) -> int | None:
    """The parent of a node in the syntactic tree, or None for a root."""
    return next((u for u, _, t in G.in_edges(node, data='_type') if t == SYNTAX), None)


def _preorder(G: nx.MultiDiGraph, root: int, keeps_path: bool) -> Iterator[tuple[int, tuple[SElement, ...]]]:
    """Visits the subtree of a node in preorder, with the path of each node.

    The path holds the elements from the root of the whole tree down to the
    node, both included; without `keeps_path`, it is empty, to save time.
    The visit uses an explicit stack, so that deep trees do not reach the
    recursion limit.
    """
    above: tuple[SElement, ...] = tuple()
    if keeps_path:
        ancestors = list()
        node = _parent(G, root)
        while node is not None:
            ancestors.append(G.nodes[node]['_selement'])
            node = _parent(G, node)
        above = tuple(reversed(ancestors))
    stack: list[tuple[int, tuple[SElement, ...]]] = [(root, above)]
    while stack:
        node, above = stack.pop()
        path = above + (G.nodes[node]['_selement'],) if keeps_path else above
        yield node, path
        stack.extend((c, path) for c in reversed(_children(G, node)))


def _is_element(selement: SElement, element: type | str) -> bool:
    """Tells whether an element is an instance of a class, or has a name.

    An alternative of macros matches by its current form too.
    """
    if isinstance(element, str):
        # a class made by a factory equals its name (see SElementMeta)
        return any(type(s) == element for s in _faces(selement))  # noqa: E721
    return any(isinstance(s, element) for s in _faces(selement))


# NOTE[GX]: an alternative of macros is a single node, so a selection by the
# class of one of its forms must look at the current one (25-dec-2026)
def _faces(selement: SElement) -> Sequence[SElement]:
    """The element and, for an alternative of macros, its current forms."""
    return getattr(selement, 'faces', (selement,))


def _is_referenced(G: nx.MultiDiGraph, node: int) -> bool:
    """Tells whether a node is the target of a reference (a `LINK` edge)."""
    return any(t == LINK for _, _, t in G.in_edges(node, data='_type'))


def _matches_typepath(path: tuple[SElement, ...], pattern: tuple[type | str, ...]) -> bool:
    """Tells whether the ancestors of a node match a partial TypePath.

    The classes of the pattern must appear, consecutive and in order, among
    the classes of the elements of the path, the last one excluded, as it is
    the node itself. Since `MacroZero` is only at node zero, a pattern that
    starts with it can only match from there.
    """
    m = len(pattern)
    classes = tuple(type(e) for e in path[:-1])
    # `==`, not `is`: a class equals its name (see SElementMeta)
    return any(classes[j - m : j] == pattern for j in range(m, len(classes) + 1))


def _is_within(path: tuple[SElement, ...], within: Any) -> bool:
    """Tells whether a path holds an element instance, or one of a class."""
    if isinstance(within, SElement):
        return any(e is within for e in path)
    # `==`, not `is`: a class equals its name (see SElementMeta)
    return any(type(s) == within for e in path for s in _faces(e))  # noqa: E721
