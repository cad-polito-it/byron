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

import importlib.util
from collections.abc import Callable
from functools import lru_cache, partial
from itertools import chain
from typing import Any

import networkx as nx

from byron.classes.frame import FrameABC, MacroBunch
from byron.classes.macro import Macro, MacroAlternative
from byron.classes.node import NODE_ZERO
from byron.classes.node_reference import NodeReference
from byron.classes.node_view import NodeView
from byron.classes.parameter import ParameterABC, ParameterFrameABC, ParameterGlobalReferenceABC
from byron.classes.selement import SElement
from byron.global_symbols import (
    PARANOIA_TYPE_ERROR,
    PARANOIA_VALUE_ERROR,
    SE_DIRECTORY,
    SYNTAX,
)
from byron.operators.graph_tools import change_macro_form, initialize_subtree, unroll_selement
from byron.operators.xover_tools import (
    _change_frame_form,
    _copy_subtrees,
    _macro_alternatives,
    _other_frame_forms,
    _repair_references,
    _subtree,
)
from byron.randy import rrandom
from byron.tools.graph import (
    get_node_parameters,
    get_successors,
    get_syntactic_tree,
    remove_nodes,
    set_successors_order,
)
from byron.tools.providers import provide_tags
from byron.tools.selector import select_nodes
from byron.user_messages import ByronOperatorFailure, user_warning
from byron.user_messages.messaging import syntax_warning_hint

__all__ = ["frame_parameter", "global_reference"]


@lru_cache(maxsize=None, typed=True)  # NOTE[GX]: fix, zeal 1 was 1.0 (17-dec-2026)
def _global_reference(
    *,
    target_name: str | None = None,
    target_frame: type[SElement] | None = None,
    first_macro: bool | None = None,
    creative_zeal: float = 1,
    scope: int | str | type[FrameABC] | None = None,
) -> type[ParameterGlobalReferenceABC]:
    """Returns a global reference parameter class."""

    class T(ParameterGlobalReferenceABC):  # NOTE[GX]: was ParameterStructuralABC (22-dec-2026)
        """The global reference class built by `_global_reference`."""

        __slots__ = ["_target_frame"]  # Preventing the automatic creation of __dict__

        TARGET_FRAME = target_frame
        FIRST_MACRO = first_macro
        CREATIVE_ZEAL = creative_zeal
        SCOPE = scope

        def __init__(self) -> None:
            super().__init__()
            # NOTE[GX] if target_frame is a string it works thanks to selement
            # string magic!
            self._target_frame = target_frame

        # NOTE[GX]: `first_macro=None` is the default of the kind of target,
        # resolved at use, as a name may be defined after the reference: the
        # first macro of each instance for a frame; for a macro, every
        # macro is an instance of its own, so the option means nothing
        # (20-dec-2026)
        def _first_macro(self) -> bool:
            """Tells whether only the first macro of an instance is a target."""
            if first_macro is None:
                return _macro_target(self._target_frame) is None
            return first_macro

        # NOTE[GX]: a scope restricts the targets, and the bunches where new
        # targets are created, to the subtree of an enclosing frame
        # (20-dec-2026)
        def _scope_instance(self) -> SElement | None:
            """Returns the enclosing frame that bounds the targets, if any.

            The frames that enclose the macro of the reference are counted
            from the nearest one, which is 0. An integer scope picks one of
            them, the outermost if it is larger than their number; a name or
            a class picks the nearest frame of that class. The `_path` tags of
            the genome must be up to date.

            Raises
            ------
            ByronOperatorFailure
                If no enclosing frame has the name or the class of the scope.
            """
            if scope is None:
                return None
            reference = self._node_reference
            assert reference is not None, f"{PARANOIA_VALUE_ERROR}: Node is unfastened"
            path = reference.graph.nodes[reference.node]['_path']
            ancestors = path[-2:0:-1]  # nearest first, without the macro and node zero
            if isinstance(scope, int):
                return ancestors[min(scope, len(ancestors) - 1)] if ancestors else None
            # `==`: a class equals its id, so a name works as the class
            enclosing = next((a for a in ancestors if type(a) == scope), None)  # noqa: E721
            if enclosing is None:
                raise ByronOperatorFailure(
                    f"no frame {scope!r} encloses the global reference: expected an enclosing frame"
                    + " — check the 'scope' of the reference, or use an integer"
                )
            return enclosing

        # (None: the sentinel for a new target, see mutate)
        # NOTE[GX]: the argument was `T`, which hid the class (22-dec-2026)
        def get_potential_targets(self, tree: nx.DiGraph) -> list[int | None]:
            r"""
            Gets the potential targets for the global reference.

            Parameters
            ----------
            tree :
                The syntactic tree of the individual; unused, as the
                targets are selected on the genome (`select_nodes`).

            Returns
            -------
            List of potential targets for the global reference.
            """

            G = self._node_reference.graph
            provide_tags(G, '_path', '_typepath', force=True)
            # NOTE[GX]: every macro is a valid target, those cast from strings
            # too; only `first_macro` restricts them (20-dec-2026)
            nodes = select_nodes(G, element=Macro, within=target_frame, order='id')
            # NOTE[GX]: with a scope, only the targets inside it (20-dec-2026)
            enclosing = self._scope_instance() if scope is not None else None
            if enclosing is not None:
                inside = set(select_nodes(G, within=enclosing))
                nodes = (n for n in nodes if n in inside)
            targets = [(n, G.nodes[n]['_typepath']) for n in nodes]
            if self._first_macro():
                # NOTE[GX]: fix, the first macro of an instance was the one
                # with the smallest id, which is no longer the first of the
                # phenotype once an operator puts a new macro at the head of
                # the instance; now it is the first in preorder, and the
                # targets keep the order of their ids (21-dec-2026)
                rank = {n: i for i, n in enumerate(select_nodes(G, element=Macro, within=target_frame))}
                first: dict[int, int] = dict()  # the first macro of each instance
                for n, p in targets:
                    instance = G.nodes[n]['_path'][p.index(target_frame)]
                    if instance not in first or rank[n] < rank[first[instance]]:
                        first[instance] = n
                kept = set(first.values())
                targets = [(n, p) for n, p in targets if n in kept]

            return [t[0] for t in targets]

        def mutate(self, strength: float = 1.0) -> None:
            """Mutates the target, possibly creating a new one."""
            assert self.is_fastened, f"{PARANOIA_VALUE_ERROR}: Node is unfastened"

            G = self._node_reference.graph
            tree = get_syntactic_tree(G)
            provide_tags(G, '_typepath')
            # a name is resolved only now, as its element may be defined later
            macro = _macro_target(self._target_frame)
            assert macro is None or not first_macro, (
                f"{PARANOIA_VALUE_ERROR}: global reference to the macro {macro!r} with 'first_macro':"
                + " expected no 'first_macro' — every macro is an instance of its own"
            )

            # first try -- if needed add None
            potential_targets = self.get_potential_targets(tree)
            # the tags are up to date: `get_potential_targets` has just set them
            enclosing = self._scope_instance() if scope is not None else None
            # NOTE[GX]: fix, the targets that existed before a creation were
            # taken from `potential_targets`, which a forced creation turns
            # into `[None]`: an old target could be chosen instead of the new
            # one, which was then removed (20-dec-2026)
            existing_targets = set(potential_targets)
            if self.value in potential_targets:
                # Force mutation to be a mutation (i.e., bring some change)
                potential_targets.remove(self.value)
                if not potential_targets and not creative_zeal:
                    raise ByronOperatorFailure("No other target for a global reference with no creative zeal")

            if not potential_targets and creative_zeal > 0:
                potential_targets = [None]
            elif isinstance(creative_zeal, int):
                # Add N = creative_zeal 'creation slots'
                potential_targets += [None] * creative_zeal
            elif rrandom.boolean(p_true=creative_zeal):
                # Force creation with p = creative_zeal
                potential_targets = [None]

            if potential_targets:
                # Don't use strength (not meaningful)
                target = rrandom.choice(potential_targets)
            else:
                target = None

            if target is None and macro is not None:
                # NOTE[GX]: a new macro is created only in a bunch of the
                # individual that can hold it, never as a tree of its own
                # hung from node zero, outside any frame; without such a
                # bunch, or if all are full, the reference fails
                # (19-dec-2026)
                hosts = _host_nodes(G, macro, enclosing)
                if hosts:
                    target = _add_to_bunch(G, rrandom.choice(hosts), macro).node
            elif target is None:
                # We need to create a new target
                # If we don't need the first macro, let's see if we can grow
                # a pool
                # NOTE[GX]: fix, growing a bunch ignored first_macro, but a new
                # macro in a bunch is not the first one of its frame
                # (13-dec-2026)
                growable_nodes = list()
                if not self._first_macro():
                    growable_nodes = list(
                        select_nodes(G, element=MacroBunch, growable=True, within=self._target_frame, order='genome')
                    )
                # NOTE[GX]: with a scope, only the bunches inside it
                # (20-dec-2026)
                if growable_nodes and enclosing is not None:
                    inside = set(select_nodes(G, within=enclosing))
                    growable_nodes = [n for n in growable_nodes if n in inside]
                if growable_nodes:
                    node = rrandom.choice(growable_nodes)
                    new_macro_type = rrandom.choice(G.nodes[node]['_selement'].POOL)
                    target = _add_to_bunch(G, node, new_macro_type).node
                elif enclosing is not None:
                    # NOTE[GX]: a new tree hangs from node zero, outside any
                    # scope, so a scoped reference cannot create one
                    # (20-dec-2026)
                    pass
                else:
                    # The new target will be a new tree in the forest
                    new_node = unroll_selement(self._target_frame, self._node_reference.graph)
                    # TODO: check this self!!!!
                    self._node_reference.graph.add_edge(NODE_ZERO, new_node.node, _type=SYNTAX)
                    initialize_subtree(new_node)

                    new_tree = get_syntactic_tree(G)
                    new_potential_targets = [
                        t for t in self.get_potential_targets(new_tree) if t not in existing_targets
                    ]
                    if self.value in new_potential_targets:
                        new_potential_targets.remove(self.value)
                    if new_potential_targets:
                        target = rrandom.choice(new_potential_targets)
                        # else, we have a problem... we didn't manage to create
                        # a suitable target

            if target is None:
                raise ByronOperatorFailure
            self.value = target

            # TODO[gx]: check this!?!?!?!?
            for ccomp in tuple(nx.weakly_connected_components(self.graph)):
                if NODE_ZERO not in ccomp:
                    # NOTE[GX]: fix, the nodes were removed in set order, and
                    # the ownership patch depends on it (18-dec-2026)
                    remove_nodes(self.graph, sorted(ccomp))

    target = f"'{target_frame}'" if isinstance(target_frame, str) else f"{target_frame}"
    if scope is not None:
        # NOTE[GX]: the scope in the name, e.g., [x @1] (20-dec-2026)
        target += f" @{scope!r}" if isinstance(scope, str) else f" @{scope}"
    T._patch_info(name=f"GlobalReference[{target}]")
    return T


def global_reference(
    target_frame: str | type[SElement],
    *,
    creative_zeal: float = 1,
    first_macro: bool | None = None,
    scope: int | str | type[FrameABC] | None = None,
) -> type[ParameterGlobalReferenceABC]:
    """Creates a structural parameter that references an element anywhere.

    The target is a macro, or the first macro of an instance of a frame, of
    the given class, or of the class with the given name. With
    `creative_zeal`, new targets are created: new macros in the bunches that
    can hold them, new frames as trees hung from node zero.

    Parameters
    ----------
    target_frame : str or type[SElement]
        The class of the targets, or its name.
    creative_zeal : int or float, optional
        An int adds that many chances to create a new target to the
        existing ones; a float in [0, 1] is the probability of creating one.
    first_macro : bool, optional
        Whether only the first macro of each instance of a frame is a
        target; by default, true for a frame and meaningless for a macro.
    scope : int, str or type[FrameABC], optional
        Restricts the targets, and the bunches where new ones are created,
        to the subtree of an enclosing frame: an int counts the enclosing
        frames from the nearest, which is 0, and stops at the outermost; a
        name or a class picks the nearest frame of that class, and without
        one the reference fails. None, the default, means no restriction.

    Returns
    -------
    type[ParameterGlobalReferenceABC]
        The parameter class.

    Examples
    --------
    >>> var = byron.g.macro('var {_node} int', _label='')
    >>> ref = byron.g.global_reference(var, scope='function')
    >>> use = byron.g.macro('{v}++', v=ref)
    """

    def _debug_hints() -> bool:
        """Warns when no macro bunch can host new targets."""
        # a bunch defined later is fine: new targets are created only when
        # the individuals are, so this is just a suggestion
        if macro is not None and not any(issubclass(b, MacroBunch) and macro in b.POOL for b in SE_DIRECTORY):
            syntax_warning_hint(
                f"New targets are created in macro bunches that can contain a {macro!r}"
                + " — define one with 'size=(0, 42, 0)'",
                stacklevel_offset=1,
            )
        return True

    assert isinstance(creative_zeal, int) or 0.0 <= creative_zeal <= 1.0, (
        f"{PARANOIA_VALUE_ERROR}: invalid creative zeal {creative_zeal!r}: expected an int or a float in [0, 1]"
    )
    # NOTE[GX]: a reference to a macro creates its targets in bunches; a name
    # is checked here only if it already names a macro (19-dec-2026)
    macro = _macro_target(target_frame)
    assert macro is None or not first_macro, (
        f"{PARANOIA_VALUE_ERROR}: global reference to the macro {macro!r} with 'first_macro':"
        + " expected no 'first_macro' — every macro is an instance of its own"
    )
    assert _debug_hints()
    # NOTE[GX]: `None` is passed on, and resolved by the class at use: the
    # first macro of each instance for a frame, meaningless for a macro
    # (20-dec-2026)
    first_macro = None if first_macro is None else bool(first_macro)
    # NOTE[GX]: a scope, by level, by name or by class (20-dec-2026)
    assert (
        scope is None
        or (isinstance(scope, int) and not isinstance(scope, bool) and scope >= 0)
        or isinstance(scope, str)
        or (isinstance(scope, type) and issubclass(scope, FrameABC))
    ), f"{PARANOIA_TYPE_ERROR}: invalid scope {scope!r}: expected an int ≥ 0, the name of a frame, or a frame class"
    return _global_reference(
        target_frame=target_frame, first_macro=first_macro, creative_zeal=creative_zeal, scope=scope
    )


def _macro_target(target: str | type[SElement] | None) -> type[Macro] | None:
    """Returns the macro a global reference targets, or None for a frame.

    Plain macros are not in `SE_DIRECTORY`, so a name is a macro only if a
    macro bunch of the directory has it in its pool, or if it is an
    alternative of macros, or one of its forms; otherwise it is a frame, or an
    element not defined yet.
    """
    if isinstance(target, str):
        pools = (b.POOL for b in SE_DIRECTORY if issubclass(b, MacroBunch))
        # NOTE[GX]: the alternatives of macros are macros, listed in the
        # directory with the frames (25-dec-2026)
        alternatives = [a for a in SE_DIRECTORY if issubclass(a, MacroAlternative)]
        forms = (a.ALTERNATIVES for a in alternatives)
        return next((m for ms in chain(pools, [alternatives], forms) for m in ms if m == target), None)
    return target if isinstance(target, type) and issubclass(target, Macro) else None


def _host_nodes(G: nx.MultiDiGraph, macro: type[Macro], enclosing: SElement | None = None) -> list[int]:
    """Lists the bunches of an individual that can take one more `macro`.

    A host is a macro bunch reachable from node zero, whose pool contains
    the macro, and below its maximum size; with `enclosing`, the instance of
    the frame that bounds the scope of the reference, only the bunches
    inside it. The list is sorted by node id, so that the draw among the
    hosts does not depend on the order of a set.
    """

    def is_host(view: NodeView) -> bool:
        """Tells whether a macro bunch can contain the macro."""
        # the selector keeps only macro bunches, which all have a pool
        return macro in getattr(view.selement, 'POOL', ())

    # NOTE[GX]: with a scope, only the bunches inside it (20-dec-2026)
    # without a scope, the visit starts from node zero, so that only the
    # nodes reachable from it are hosts
    within = enclosing if enclosing is not None else NODE_ZERO
    return list(select_nodes(G, element=MacroBunch, growable=True, within=within, where=is_host, order='id'))


def _add_to_bunch(G: nx.MultiDiGraph, bunch: int, macro_type: type[Macro]) -> NodeReference:
    """Adds a new macro to a bunch, in a random place, and initializes it."""
    macros_in_bunch = list(get_successors(NodeReference(G, bunch)))
    new_macro = unroll_selement(macro_type, G)
    G.add_edge(bunch, new_macro.node, _type=SYNTAX)
    # NOTE[GX]: move the new macro to its place before initializing it, so
    # that its local references see their true siblings (18-dec-2026)
    if macros_in_bunch:
        i = rrandom.random_int(0, len(macros_in_bunch) + 1)
        set_successors_order(NodeReference(G, bunch), macros_in_bunch[:i] + [new_macro.node] + macros_in_bunch[i:])
    initialize_subtree(new_macro)
    return new_macro


@lru_cache(maxsize=None, typed=True)  # typed: a zeal of 1 is not one of 1.0
def _frame_parameter(
    target_frame: str | type[FrameABC],
    creative_zeal: int | float,
    strip: str | Callable[[str], str] | None,
) -> type[ParameterFrameABC]:
    """Creates the class of a frame parameter, see `frame_parameter`."""

    class T(ParameterFrameABC):
        """The frame reference class built by `frame_reference`."""

        __slots__ = []  # Preventing the automatic creation of __dict__

        TARGET_FRAME = target_frame
        CREATIVE_ZEAL = creative_zeal
        # a static method, or a function would be bound to the parameter
        STRIP = staticmethod(strip) if callable(strip) else strip  # ty: ignore[invalid-assignment]

        def get_potential_targets(self, tree: nx.DiGraph) -> list[int]:
            """Lists the packed trees that the parameter may target.

            A tree qualifies if it hangs from node zero, is an instance of the
            target frame, is the target of a frame parameter, and does not
            reach the node of this parameter, which would make a cycle.

            Parameters
            ----------
            tree :
                The syntactic tree of the individual; unused, as the
                targets are selected on the genome (`select_nodes`).
            """
            G = self.graph
            view = _packing_view(G)
            # `element` takes the class or its name (see SElementMeta)
            return list(
                select_nodes(
                    G,
                    element=target_frame,
                    depth=1,
                    referenced=True,
                    where=lambda v: not nx.has_path(view, v.id, self.node),
                )
            )

        def mutate(self, strength: float = 1.0) -> None:
            """Shares a packed tree or creates one, or changes the tree.

            Without a target, the parameter draws between the trees it may
            share and a new one, as a global reference does, whatever the
            `strength`. With a target, a `strength` of 0 leaves the tree as
            it is, and a `strength` of 1 gives it a new random tree. In
            between, the number of steps is drawn as `while rand() <
            strength`, and the steps change a copy of the tree: each one
            mutates a parameter of a macro, or turns an alternative, e.g.,
            a production of a `bnf`, into another one, generated from
            scratch. If other frame parameters share the old tree, the zeal
            decides whether they get the new one too.
            """
            assert self.is_fastened, f"{PARANOIA_VALUE_ERROR}: Node is unfastened"
            G = self.graph

            old_tree = self.value
            # NOTE[GX]: a partial mutation changes a copy of the tree, step by
            # step, instead of replacing it with a new one (18-dec-2026)
            steps = 0
            if old_tree is not None and strength < 1:
                while strength > 0 and rrandom.boolean(p_true=strength):
                    steps += 1
                if not steps:
                    return

            if old_tree is None:
                target = _draw(self.get_potential_targets(get_syntactic_tree(G)), creative_zeal)
                if target is not None:
                    self.value = target
                    return
                followers = [self]
            else:
                others = [
                    p
                    for _, p in get_node_parameters(G)
                    if isinstance(p, ParameterFrameABC) and p is not self and p.value == old_tree
                ]
                if others and _draw([True], creative_zeal):
                    followers = [self] + others  # they all change together
                else:
                    followers = [self]

            if steps:
                # the copy is linked before it changes, as a new tree is
                new_tree = _copy_packed_tree(G, old_tree)
                G.add_edge(NODE_ZERO, new_tree, _type=SYNTAX)
                for p in followers:
                    p.value = new_tree
                for _ in range(steps):
                    _mutate_packed_tree(G, new_tree, strength)
                return

            # the new tree is linked before it is initialized, so that its own
            # frame parameters never choose a tree that would contain them
            new_tree = unroll_selement(target_frame, G)
            G.add_edge(NODE_ZERO, new_tree.node, _type=SYNTAX)
            for p in followers:
                p.value = new_tree.node
            initialize_subtree(new_tree)

    if isinstance(target_frame, str):
        T._patch_info(name=f"FrameParameter['{target_frame}']")
    else:
        T._patch_info(name=f"FrameParameter[{target_frame}]")
    return T


def frame_parameter(
    target_frame: str | type[FrameABC] | type[MacroAlternative],
    *,
    creative_zeal: int | float = 1.0,
    strip: bool | str | Callable[[str], str] | None = True,
) -> type[ParameterFrameABC]:
    """Class factory: Returns the class of a parameter that writes a frame.

    The parameter unrolls an instance of `target_frame` as a separate tree
    hung from node zero, and references its root with a `LINK` edge, as a
    global reference does. In the phenotype, the tree is not written on its
    own: its text, as a single string, takes the place of the placeholder of
    the parameter in the macro. The genetic operators change the nodes of the
    tree as any other node, while a mutation of the parameter itself replaces
    the whole tree with a new random one.

    Several frame parameters may share a tree, and then write the same text.
    `creative_zeal` controls how eagerly a parameter avoids sharing. When it
    gets its first target, an integer zeal adds that many creation slots to
    the trees it may share, and a float in `[0, 1]` is the probability of
    creating a new tree; with no tree to share, it always creates one. When
    the parameter mutates a shared tree, the zeal decides in the same way
    whether only this parameter gets the new tree or all the sharing
    parameters do. The default, `1.0`, gives each parameter its own tree.

    The text of the tree starts from the extra parameters of the frames
    around the macro, and `strip` tells how it is then processed:

    - `True` (the default) or `' '`: the texts of the macros are joined with
      a single space, and any other run of whitespace becomes one too;
    - `''`: the texts of the macros are joined with nothing;
    - `None` or `False`: the tree is dumped as it is;
    - a callable `f`, from `str` to `str`: the tree is dumped as it is, and
      the text is `f` of the dump;
    - `'sympy'`: the texts of the macros are joined with a single space,
      parsed as an expression, and written back by SymPy. The text is parsed
      with
      `sympy.parsing.sympy_parser.parse_expr`, see
      https://docs.sympy.org/latest/modules/parsing.html. SymPy may
      interpret some elements of the text in its own way, e.g., its names,
      such as `I`, `E` or `N`, and its numbers; Byron reads every name as a
      symbol and `^` as a power, and keeps a text that does not parse, with
      a warning. SymPy evaluates constant arithmetic exactly, so `'sympy'`
      may take very long on a tree with huge constant powers: `9**8**9`
      does not finish in two minutes on the development machine.

    Any other string, or `'sympy'` without SymPy installed, is ignored,
    with a warning, as if it were `None`. When the tree is stripped, the node
    information is left out, and the extra parameters of its own elements still
    win: a macro with ``_text_after_macro=''`` stays glued to the next one. A
    `bnf` has a `strip` of its own, applied before this one; with `''`, a
    `bnf` that would join its tokens with a space joins them with nothing.

    A frame may contain a frame parameter of itself, through its name, as a
    `bnf` frame contains `SELF`; the recursion must end on its own.

    Parameters
    ----------
    target_frame :
        The frame, an alternative of macros, or the name of one of them.
    creative_zeal :
        An integer number of creation slots, or a probability of creation.
    strip :
        How the text of the tree is processed.

    Returns
    -------
    type[ParameterFrameABC]
        The class of the parameter.

    Examples
    --------
    A condition packed in one line, and a block written one statement per
    line

    >>> cond = bnf([[var], [var, op, SELF]], name='cond')
    >>> block = bunch([assignment], size=(1, 5))
    >>> statement = macro(
    ...     'if {c} then {b}end',
    ...     c=frame_parameter(cond),
    ...     b=frame_parameter(block, strip=False),
    ... )

    An arithmetic expression simplified by SymPy, e.g.,
    `x * x + x * x * ( 3 + 2 )` is written as `6*x**2`

    >>> expr = bnf([[var], [var, op, SELF]], name='expr')
    >>> assignment = macro('y = {e}', e=frame_parameter(expr, strip='sympy'))
    """
    # NOTE[GX]: an alternative of macros, which was a frame, is still accepted
    # (25-dec-2026)
    assert isinstance(target_frame, str) or (
        isinstance(target_frame, type) and issubclass(target_frame, (FrameABC, MacroAlternative))
    ), (
        f"{PARANOIA_TYPE_ERROR}: invalid target frame {target_frame!r}: expected a frame, an alternative of macros,"
        + " or the name of one of them"
    )
    assert (isinstance(creative_zeal, int) and creative_zeal >= 0) or (
        isinstance(creative_zeal, float) and 0.0 <= creative_zeal <= 1.0
    ), (
        f"{PARANOIA_VALUE_ERROR}: invalid creative zeal {creative_zeal!r}: expected an int >= 0 or a float in [0, 1]"
        + " — an int adds creation slots, a float is a probability"
    )
    return _frame_parameter(target_frame, creative_zeal, _normalize_strip(strip))


def _normalize_strip(
    strip: bool | str | Callable[[str], str] | None,
) -> str | Callable[[str], str] | None:
    """Checks and reduces the `strip` of `frame_parameter` and of `bnf`.

    Equal options get the same value, and thus the same cached class: `True`
    becomes `' '`, and `False` becomes `None`. The other values are `''`,
    `'sympy'` and the callables. The empty string is false: compare the
    result with `None`.
    """
    assert isinstance(strip, (bool, str)) or strip is None or callable(strip), (
        f"{PARANOIA_TYPE_ERROR}: invalid strip {strip!r}: expected a bool, a str, a callable or None"
    )
    # NOTE[GX]: a separator tells how the tokens are joined; `True` joined them
    # with nothing, `''` did not strip, and `'strip'` was an alias of `True`
    # (26-dec-2026)
    if strip is True:
        return ' '
    if strip is False or strip is None:
        return None
    if strip in ('', ' '):
        return strip
    if strip == 'sympy':
        if importlib.util.find_spec('sympy') is None:
            user_warning(
                "SymPy is not installed: expected the module 'sympy' for strip='sympy' — the tree is not stripped",
                stacklevel_offset=1,
            )
            return None
        return 'sympy'
    if isinstance(strip, str):
        user_warning(
            f"unknown strip {strip!r}: expected a bool, ' ', '', 'sympy', a callable or None — the tree is not stripped",
            stacklevel_offset=1,
        )
        return None
    return strip


def _copy_packed_tree(G: nx.MultiDiGraph, root: int) -> int:
    """Copies a packed tree inside its graph, and returns the new root.

    The structural parameters of the copy point to the copy of their target
    if it is in the tree, and to the same target otherwise, e.g., a nested
    frame parameter shares the tree of the original. The new root is not
    linked to any node.
    """
    old_nodes = _subtree(G, root)
    (new_root,) = _copy_subtrees(G, [root], G, copy_packed=False)
    # the new nodes are created in preorder, so the two lists match
    for old, new in zip(old_nodes, _subtree(G, new_root), strict=True):
        for key, param in G.nodes[old].items():
            if not isinstance(param, ParameterABC) or param.reference is None:
                continue
            if G.nodes[new][key].value is None:
                G.nodes[new][key].value = param.value
    return new_root


def _mutate_packed_tree(G: nx.MultiDiGraph, root: int, strength: float) -> None:
    """Applies one step of the partial mutation of a frame parameter.

    The step picks one of the macros with parameters and of the alternatives
    with more than one form of the tree. A macro mutates one of its parameters
    with `strength`. An alternative, of macros or of frames, takes another
    form, a new random one (see `change_macro_form` and `_change_frame_form`).
    The references left without a legal target get a new one.

    Raises
    ------
    ByronOperatorFailure
        If no node can change, or if the new subtree would be nested too
        deep.
    """
    candidates: list[partial[None]] = list()
    for node in _subtree(G, root):
        parameters = [p for p in G.nodes[node].values() if isinstance(p, ParameterABC)]
        # NOTE[GX]: the alternatives of macros are single nodes, which may have
        # parameters too: they can change in two ways (25-dec-2026)
        for alternative in _macro_alternatives(G, node):
            candidates.append(partial(change_macro_form, NodeReference(G, node), alternative))
        if parameters:
            candidates.append(partial(_mutate_one, parameters, strength))
        elif _other_frame_forms(G, node):
            candidates.append(partial(_change_frame_form, G, node))
    if not candidates:
        raise ByronOperatorFailure("Nothing to mutate in the packed tree")

    step = rrandom.choice(candidates)
    step()
    if step.func is not _mutate_one:  # a new form may break the references
        _repair_references(G)


def _mutate_one(parameters: list[ParameterABC], strength: float) -> None:
    """Mutates one of the parameters, drawn uniformly."""
    rrandom.choice(parameters).mutate(strength)


def _draw(options: list, zeal: int | float) -> Any:
    """Draws one of the options, or `None` for a new tree.

    As in global references, an integer zeal adds that many creation slots
    to the options, and a float one is the probability of a creation. With
    no options, the result is always `None`.
    """
    if not options:
        return None
    if isinstance(zeal, int):
        return rrandom.choice(options + [None] * zeal)
    if rrandom.boolean(p_true=zeal):
        return None
    return rrandom.choice(options)


def _packing_view(G: nx.MultiDiGraph) -> nx.MultiDiGraph:
    """A view of the genome along which the text of a packed tree flows.

    It keeps the `SYNTAX` edges and the `LINK` edges of the frame
    parameters: the text of a tree includes the text of every node it
    reaches.
    """
    keys = {p.key for _, p in get_node_parameters(G) if isinstance(p, ParameterFrameABC)}
    return nx.subgraph_view(G, filter_edge=lambda u, v, k: G.edges[u, v, k]['_type'] == SYNTAX or k in keys)
