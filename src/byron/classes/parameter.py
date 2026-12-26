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
    'ParameterABC',
    'ParameterAlternative',
    'ParameterArrayABC',
    'ParameterChoiceABC',
    'ParameterFloatABC',
    'ParameterFloatArrayABC',
    'ParameterFrameABC',
    'ParameterGlobalReferenceABC',
    'ParameterIntegerABC',
    'ParameterLocalReferenceABC',
    'ParameterSharedABC',
    'ParameterStructuralABC',
]

from abc import abstractmethod
from collections.abc import Callable
from copy import deepcopy
from typing import Any, Self

from networkx.classes import DiGraph, MultiDiGraph

from byron.classes.ids import IDS
from byron.classes.jsonable import Jsonable, SerializationError
from byron.classes.node_reference import NodeReference
from byron.classes.paranoid import Paranoid
from byron.classes.selement import SElement
from byron.global_symbols import LINK, PARANOIA_VALUE_ERROR
from byron.user_messages import check_valid_type


class ParameterABC(SElement, Paranoid, Jsonable):
    """Generic class for storing a Macro parameter"""

    __slots__ = ['_key', '_value']  # Preventing the automatic creation of __dict__

    # NOTE[GX]: such a value is not evolved: each dump replaces it with the
    # position of the parameter among those of its kind (26-dec-2026)
    NUMBERED_AT_DUMP: bool = False

    @staticmethod
    def generate_new_key() -> int:
        """Returns a new unique key for a parameter."""
        return IDS.next('parameter')  # NOTE[GX]: see ids.py (17-dec-2026)

    def __init__(self) -> None:
        self._key = ParameterABC.generate_new_key()
        self._value = None

    def __eq__(self, other: ParameterABC) -> bool:
        if type(self) != type(other):  # noqa: E721 (classes compare by id, see SElementMeta)
            return False
        else:
            return self.key == other.key and self.value == other.value

    def __hash__(self) -> int:
        return hash((self.__class__, self.key, self.value))

    def __str__(self) -> str:
        return str(self.value)

    def __format__(self, format_spec: str) -> str:
        return format(self.value, format_spec)

    @property
    def key(self) -> int:
        """The key that identifies the parameter."""
        return self._key

    @property
    def value(self) -> Any:  # (Any: the value depends on the parameter)
        """The value of the parameter."""
        return self._value

    @value.setter
    def value(self, new_value: Any) -> None:
        assert self.is_correct(new_value), f"{PARANOIA_VALUE_ERROR}: Invalid value: {new_value}"
        self._value = new_value

    @abstractmethod
    def mutate(self, strength: float = 1.0) -> None:
        """Mutates the value of the parameter with the given strength."""
        raise NotImplementedError

    # NOTE[GX]: a reference may be the parameter itself or the form of an
    # alternative; these three members hide the difference, so the rest of
    # the code looks at `reference`, not at the class (25-dec-2026)
    @property
    def reference(self) -> ParameterStructuralABC | None:
        """The structural parameter that holds the target, if there is one."""
        return None

    @property
    def is_numbered_at_dump(self) -> bool:
        """Tells whether the dump assigns the value."""
        return self.NUMBERED_AT_DUMP

    def fasten(self, node_reference: NodeReference) -> None:
        """Binds the parameter to a node; only references need it."""

    def unfastened_copy(self) -> Self:
        """A copy bound to no node, in which a reference has no target."""
        return deepcopy(self)

    def to_json(self) -> dict:
        """The value, as JSON-able data."""
        if not _is_json_value(self.value):
            raise SerializationError(
                f"Can't serialize the value {self.value!r} of {type(self)!r}: expected a JSON value"
                + " — define 'to_json' and 'from_json' in the parameter class"
            )
        return {'value': self.value}

    def from_json(self, data: dict) -> None:
        """Restores the parameter from JSON-able data."""
        try:
            self.value = data['value']
        except (KeyError, AssertionError) as problem:
            raise SerializationError(f"{type(self)!r}: invalid value: {problem}") from problem


class ParameterIntegerABC(ParameterABC):
    """Parameter whose value is an integer in a half-open range.

    Classes are created by `byron.g.integer_parameter`; they mutate with a
    creep, i.e., by small steps of ±1.
    """

    __slots__ = []  # Preventing the automatic creation of __dict__

    TYPE: type
    MIN: int
    MAX: int


class ParameterFloatABC(ParameterABC):
    """Parameter whose value is a float in a half-open range.

    Classes are created by `byron.g.float_parameter` and
    `byron.g.ieee_float_parameter`, whose range includes both ends; they
    mutate as in an evolution strategy: each instance carries its own
    standard deviation,
    `_sigma`, that adapts itself at each mutation.

    Attributes
    ----------
    SIGMA : float
        The standard deviation of a new instance.
    INITIAL : float | tuple[float, float] | None
        The value, or the range, of a draw; `None` is the whole range.
    DEFAULT_INITIAL : float | tuple[float, float] | None
        The `INITIAL` of a class created with no `initial_value`.
    BITS : int | None
        The size of the IEEE 754 format, if the values are those of one.
    """

    __slots__ = ['_sigma']  # Preventing the automatic creation of __dict__

    TYPE: type
    MIN: float
    MAX: float
    SIGMA: float
    INITIAL: float | tuple[float, float] | None = None
    DEFAULT_INITIAL: float | tuple[float, float] | None = None
    BITS: int | None = None
    _sigma: float

    def to_json(self) -> dict:
        """The value and its standard deviation, as JSON-able data."""
        return {'value': self.value, 'sigma': self._sigma}

    def from_json(self, data: dict) -> None:
        """Restores the value and the sigma from JSON-able data."""
        try:
            self.value = data['value']
            self._sigma = float(data.get('sigma', self.SIGMA))
        except (KeyError, AssertionError, TypeError, ValueError) as problem:
            raise SerializationError(f"{type(self)!r}: invalid value: {problem}") from problem


class ParameterArrayABC(ParameterABC):
    """Abstract base class of the parameters holding an array of values."""

    __slots__ = ['_raw_value']  # Preventing the automatic creation of __dict__

    def to_json(self) -> dict:
        """The value and its list of symbols, as JSON-able data."""
        return {
            'value': self.value,
            'raw': list(self._raw_value) if self._raw_value is not None else None,
        }

    def from_json(self, data: dict) -> None:
        """Restores the value and the symbols from JSON-able data."""
        try:
            # older checkpoints saved the integers of a range as such
            self._raw_value = None if data['raw'] is None else [str(s) for s in data['raw']]
            self.value = data['value']
        except (KeyError, AssertionError, TypeError) as problem:
            raise SerializationError(f"{type(self)!r}: invalid value: {problem}") from problem


class ParameterFloatArrayABC(ParameterABC):
    """Parameter whose value is a fixed-length array of floats.

    Classes are created by `byron.g.float_array_parameter`; they mutate as
    the float parameters, with a single standard deviation, `_sigma`, for all
    the elements. The value is the string of the elements, joined by `SEP`;
    `_raw_value` keeps the list of floats.

    Attributes
    ----------
    SIGMA : float
        The standard deviation of a new instance.
    """

    __slots__ = ['_raw_value', '_sigma']  # Preventing the automatic creation of __dict__

    RANGE: tuple[float, float]
    LENGTH: int
    SEP: str
    SIGMA: float
    _sigma: float
    _raw_value: list[float] | None

    def to_json(self) -> dict:
        """The value, its floats and their sigma, as JSON-able data."""
        raw = list(self._raw_value) if self._raw_value is not None else None
        return {'value': self.value, 'raw': raw, 'sigma': self._sigma}

    def from_json(self, data: dict) -> None:
        """Restores the value, the symbols and the sigma from JSON-able data."""
        try:
            self._raw_value = None if data['raw'] is None else [float(e) for e in data['raw']]
            self.value = data['value']
            self._sigma = float(data.get('sigma', self.SIGMA))
        except (KeyError, AssertionError, TypeError, ValueError) as problem:
            raise SerializationError(f"{type(self)!r}: invalid value: {problem}") from problem


# NOTE[GX]: the classes of the parameters made by the factories derive from
# one of the ABCs of this module, the counter excepted, and
# `byron.operators.mutations` creates one parameter mutation for each ABC;
# so, a new ABC here gets its own mutation (22-dec-2026)
class ParameterChoiceABC(ParameterABC):
    """Parameter whose value is one of a fixed list of alternatives.

    Classes are created by `byron.g.choice_parameter`.
    """

    __slots__ = []  # Preventing the automatic creation of __dict__


class ParameterSharedABC(ParameterABC):
    """Parameter whose value is shared by all its instances in a genome.

    Classes are created by `byron.g.make_shared_parameter`. An instance is
    bound to a genome with `bind` when it enters it; until then, it shares
    the value of all the unbound instances of its class.
    """

    __slots__ = []  # Preventing the automatic creation of __dict__

    @abstractmethod
    def bind(self, genome: MultiDiGraph) -> None:
        """Binds the instance to the value of its class in a genome."""
        raise NotImplementedError

    @abstractmethod
    def pass_ownership(self, genome: MultiDiGraph) -> None:
        """Gives the value, if the instance owns it, to another instance.

        It is called when the instance leaves the genome, so that the value
        can still change (see `byron.tools.graph.remove_nodes`).
        """
        raise NotImplementedError


class ParameterStructuralABC(ParameterABC):
    """Generic class for storing a Macro structural parameter"""

    __slots__ = ['_node_reference']  # Preventing the automatic creation of __dict__

    _node_reference: NodeReference | None

    def __init__(self) -> None:
        super().__init__()
        self._node_reference = None

    @property
    def reference(self) -> ParameterStructuralABC:
        """The parameter itself."""
        return self

    def unfastened_copy(self) -> Self:
        """A new parameter of the same class, without node and target."""
        # a deep copy would also copy the whole genome
        return type(self)()

    def fasten(self, node_reference: NodeReference) -> None:
        """Binds the parameter to a node of a genome."""
        assert check_valid_type(node_reference, NodeReference)
        assert check_valid_type(node_reference.graph, MultiDiGraph)
        assert check_valid_type(node_reference.node, int)
        assert node_reference.node in node_reference.graph, (
            f"{PARANOIA_VALUE_ERROR}: node {node_reference.node} is not in the graph"
        )
        self._node_reference = node_reference
        old_value = self.value
        if old_value:
            self.value = None
        self._key = ParameterABC.generate_new_key()
        if old_value:
            self.value = old_value

    def unfasten(self) -> None:
        """Detaches the parameter from its node."""
        self._node_reference = None

    def to_json(self) -> dict:
        """The target node, as JSON-able data."""
        return {'target': None if self.value is None else int(self.value)}

    def from_json(self, data: dict) -> None:
        """Restores the target node from JSON-able data."""
        # the parameter must be fastened to its node, and the target must exist
        from byron.classes.node import Node

        target = data.get('target')
        if target is not None and Node(target) not in self.graph:
            raise SerializationError(f"{type(self)!r}: the target node {target} does not exist")
        self.value = None if target is None else Node(target)

    @property
    def graph(self) -> MultiDiGraph:
        """The genome the parameter is fastened to."""
        assert self.is_fastened, f"{PARANOIA_VALUE_ERROR}: Structural parameter is not fastened"
        return self._node_reference.graph

    @property
    def node(self) -> int:
        """The node the parameter is fastened to."""
        assert self.is_fastened, f"{PARANOIA_VALUE_ERROR}: Structural parameter is not fastened"
        return self._node_reference.node

    @property
    def is_fastened(self) -> bool:
        """Tells whether the parameter is bound to a node."""
        return self._node_reference is not None

    @property
    def value(self) -> Any:  # (Any: the target node, or None)
        """The target node of the parameter, `None` if there is none."""
        assert self.is_fastened, (
            f"{PARANOIA_VALUE_ERROR}: Attempt to access the value of an unfastened structural parameter"
        )
        if self._node_reference is None:
            return None
        return next(
            (v for u, v, k in self._node_reference.graph.edges(self._node_reference.node, keys=True) if k == self.key),
            None,
        )

    @value.setter
    def value(self, target: Any) -> None:
        old_target_node = self.value
        if isinstance(target, NodeReference):
            target_node = target.node
            assert target.graph == self._node_reference.graph, f"{PARANOIA_VALUE_ERROR}: Graph mismatch"
        else:
            target_node = target
        if old_target_node is not None:
            self._node_reference.graph.remove_edge(self._node_reference.node, old_target_node, self.key)
        if target_node is not None:
            self._node_reference.graph.add_edge(self._node_reference.node, target_node, key=self.key, _type=LINK)

    def __str__(self) -> str:
        return format(self, '')

    def __format__(self, format_spec: str) -> str:
        target = self.value
        return format(self.value, format_spec) if target is not None else "*UNSET*"

    def is_correct(self, obj: Any) -> bool:
        """Tells whether `obj` is a valid target for the parameter."""
        # ParameterABC does not have a is_correct() function:
        # if not super().is_correct(obj):
        #    return False
        if not self.is_fastened:
            return False
        target = self.value
        if target is None:
            return False
        assert check_valid_type(obj, int)
        # TODO: To do?
        return True


class ParameterLocalReferenceABC(ParameterStructuralABC):
    """Structural parameter that points to a sibling of its macro.

    The target is a sibling in the syntactic tree, before the node of the
    parameter, after it, or the node itself, as the class allows;
    `potential_targets` lists the legal ones. Classes are created by
    `byron.g.local_reference`.
    """

    __slots__ = []  # Preventing the automatic creation of __dict__

    @property
    @abstractmethod
    def potential_targets(self) -> list[int]:
        """The siblings the parameter may point to, in phenotype order."""
        raise NotImplementedError


class ParameterGlobalReferenceABC(ParameterStructuralABC):
    """Structural parameter that points to a node anywhere in the genome.

    The target is a macro, or the first macro of an instance of a frame, of
    the class the parameter names; with a creative zeal, a new target may
    be created when the parameter is initialized or mutated.
    `get_potential_targets` lists the existing legal targets. Classes are
    created by `byron.g.global_reference`.
    """

    __slots__ = []  # Preventing the automatic creation of __dict__

    # (None: the sentinel for a new target, see `byron.grammar`)
    @abstractmethod
    def get_potential_targets(self, tree: DiGraph) -> list[int | None]:
        """Lists the nodes the parameter may point to, given the structure."""
        raise NotImplementedError


class ParameterFrameABC(ParameterStructuralABC):
    """Structural parameter that writes a whole frame in its macro.

    The target of a frame parameter is the root of a tree hung from node
    zero, an instance of `TARGET_FRAME`. `Individual.create_phenotype` leaves
    such a packed tree out of the phenotype, and writes its text, as a single
    string, where the macro has the placeholder of the parameter. Outside a
    phenotype, the parameter prints the target node, as any structural
    parameter.

    Classes are created by `byron.g.frame_parameter`.

    Attributes
    ----------
    TARGET_FRAME : type | str
        The frame, or its name.
    CREATIVE_ZEAL : int | float
        How eagerly the parameter creates a new tree instead of sharing one.
    STRIP : str | Callable[[str], str] | None
        How the text of the tree is processed: `' '` and `''` join the texts
        of its macros with a space or with nothing, `'sympy'` joins them with
        a space and simplifies the result with SymPy (see
        https://docs.sympy.org/latest/modules/parsing.html, since SymPy may
        interpret some elements of the text), a callable is applied to the
        dump, and `None` leaves it as it is.
    """

    __slots__ = []  # Preventing the automatic creation of __dict__

    TARGET_FRAME: type | str
    CREATIVE_ZEAL: int | float
    STRIP: str | Callable[[str], str] | None

    @abstractmethod
    def get_potential_targets(self, tree: DiGraph) -> list[int]:
        """Lists the packed trees the parameter may target."""
        raise NotImplementedError


# NOTE[GX]: not named `ParameterAlternativeABC` on purpose, or it would get a
# parameter mutation of its own beside `parameter_alternative_mutation`
# (25-dec-2026)
class ParameterAlternative(ParameterABC):
    """Parameter that takes the form of one of several parameters.

    Classes are created by `byron.g.alternative`, or by `P1 | P2`. An
    instance holds its current form, an instance of one of `ALTERNATIVES`,
    whose value is its value; until it is initialized, it has neither. A
    form may be a `ParameterAlternative` too, or a local or a global
    reference: as a reference needs its node, the alternative is fastened to
    it as well, and fastens each new form.

    Attributes
    ----------
    ALTERNATIVES : tuple[type[ParameterABC], ...]
        The classes of the possible forms.
    form : ParameterABC | None
        The current form, `None` until the parameter is initialized.
    levels : list[ParameterAlternative]
        The alternative, its form if it is an alternative too, and so on.
    reference : ParameterStructuralABC | None
        The reference that is the current form, at any level, if it is one.
    """

    __slots__ = ['_form', '_node_reference']  # Preventing the automatic creation of __dict__

    ALTERNATIVES: tuple[type[ParameterABC], ...]

    _form: ParameterABC | None
    _node_reference: NodeReference | None

    def __init__(self) -> None:
        super().__init__()
        self._form = None
        self._node_reference = None

    def __str__(self) -> str:
        return str(self._form)

    def __format__(self, format_spec: str) -> str:
        return format(self._form, format_spec)

    @abstractmethod
    def change_form(self) -> None:
        """Gives the parameter another form, with a random value."""
        raise NotImplementedError

    @property
    def form(self) -> ParameterABC | None:
        """The current form."""
        return self._form

    @property
    def levels(self) -> list[ParameterAlternative]:
        """The alternatives nested in each other, from the outermost."""
        return [self, *(self._form.levels if isinstance(self._form, ParameterAlternative) else ())]

    @property
    def reference(self) -> ParameterStructuralABC | None:
        """The current form, at any level, if it is a reference."""
        return None if self._form is None else self._form.reference

    def fasten(self, node_reference: NodeReference) -> None:
        """Binds the alternative and its current form to a node."""
        self._node_reference = node_reference
        if self._form is not None:
            self._form.fasten(node_reference)

    def unfastened_copy(self) -> Self:
        """A copy bound to no node, in the same form."""
        new = type(self)()
        new._key = self._key  # as in the copy of a plain parameter
        new._form = None if self._form is None else self._form.unfastened_copy()
        return new

    @property
    def is_numbered_at_dump(self) -> bool:
        """Tells whether the dump assigns the value of the current form."""
        return self._form is not None and self._form.NUMBERED_AT_DUMP

    @property
    def value(self) -> Any:  # (Any: the value depends on the form)
        """The value of the current form."""
        return None if self._form is None else self._form.value

    @value.setter
    def value(self, new_value: Any) -> None:
        assert self._form is not None, (
            f"{PARANOIA_VALUE_ERROR}: {self!r} has no form: expected an initialized parameter"
        )
        self._form.value = new_value

    def is_correct(self, obj: Any) -> bool:
        """Tells whether `obj` is correct for the current form."""
        return self._form is not None and self._form.is_correct(obj)  # ty: ignore[missing-attribute]

    def run_paranoia_checks(self) -> bool:
        """Runs the paranoia checks of the current form."""
        assert self._form is not None, (
            f"{PARANOIA_VALUE_ERROR}: {self!r} has no form: expected an initialized parameter"
        )
        return self._form.run_paranoia_checks() and super().run_paranoia_checks()

    def to_json(self) -> dict:
        """The index of the form and its data, as JSON-able data."""
        if self._form is None:
            return {'form': None}
        return {'form': self.ALTERNATIVES.index(type(self._form)), 'parameter': self._form.to_json()}

    def from_json(self, data: dict) -> None:
        """Restores the form and its value from JSON-able data."""
        try:
            form = None if data['form'] is None else self.ALTERNATIVES[data['form']]()
            if form is not None:
                if self._node_reference is not None:  # a target needs the genome
                    form.fasten(self._node_reference)
                form.from_json(data['parameter'])
        except (KeyError, IndexError, TypeError) as problem:
            raise SerializationError(f"{type(self)!r}: invalid form: {problem}") from problem
        self._form = form


def _is_json_value(value: Any) -> bool:
    """Checks whether a value survives a JSON round trip unchanged."""
    if value is None or isinstance(value, (bool, int, float, str)):
        return True
    return isinstance(value, list) and all(_is_json_value(v) for v in value)
