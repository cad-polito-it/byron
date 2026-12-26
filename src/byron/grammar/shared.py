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

# NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
from __future__ import annotations

__all__ = ["make_shared_parameter"]

from typing import Any

from networkx import MultiDiGraph

from byron.classes.parameter import ParameterABC, ParameterAlternative, ParameterSharedABC, ParameterStructuralABC
from byron.global_symbols import ATTRIBUTE_SHARED, PARANOIA_TYPE_ERROR


class _SharedValue:
    """The value shared by the instances of a shared parameter.

    It wraps an instance of the parameter, which holds the value, and
    remembers the owner, the only instance that can change it.
    """

    __slots__ = ['owner', 'parameter']

    def __init__(self, parameter: ParameterABC) -> None:
        self.parameter = parameter
        self.owner = None


def _holds_references(parameter: type[ParameterABC]) -> bool:
    """Tells whether a parameter is a reference, or may take its form."""
    return issubclass(parameter, ParameterStructuralABC) or (
        issubclass(parameter, ParameterAlternative) and any(_holds_references(a) for a in parameter.ALTERNATIVES)
    )


def make_shared_parameter(parameter: type[ParameterABC]) -> type[ParameterABC]:
    """Class factory: Returns the class of a parameter shared in a genome.

    All the instances of the class in a genome have the same value: the
    first one bound to the genome, the owner, changes it, and the others
    follow. Each genome has its own value, and a clone gets a copy of it.
    Instances that are not in a genome share one value too.

    Parameters
    ----------
    parameter :
        The class of the wrapped parameter. It cannot be a reference, nor an
        alternative with a reference among its forms: the target of a
        reference belongs to its own node.

    Returns
    -------
    type[ParameterABC]
        The class of the shared parameter.
    """
    assert not _holds_references(parameter), (
        f"{PARANOIA_TYPE_ERROR}: reference in the shared parameter {parameter!r}:"
        + " expected a parameter that does not depend on its node"
    )
    unbound = _SharedValue(parameter())

    class T(ParameterSharedABC):
        """The shared parameter class built by `shared_parameter`."""

        __slots__ = ['_shared']

        WRAPPED = parameter

        def __init__(self) -> None:
            super().__init__()
            self._shared = None

        def bind(self, genome: MultiDiGraph) -> None:
            """Binds the instance to the value of its class in a genome.

            The first instance bound to a genome creates the value and owns
            it; the others only read it.
            """
            values = genome.graph.setdefault(ATTRIBUTE_SHARED, dict())
            if T not in values:
                values[T] = _SharedValue(parameter())
            self._shared = values[T]
            if self._shared.owner is None:
                self._shared.owner = self

        def pass_ownership(self, genome: MultiDiGraph) -> None:
            """Gives the value, if the instance owns it, to another instance.

            The new owner is the first other instance of the class bound to
            the same value in the genome, in graph order. With none left, the
            value has no owner, and the next instance bound to the genome
            takes it. It is called when the instance leaves the genome (see
            `byron.tools.graph.remove_nodes`), never on a plain access.

            Parameters
            ----------
            genome : MultiDiGraph
                The genome that the instance left.
            """
            if not self.is_owner:
                return
            self._shared.owner = next(
                (
                    p
                    for n in genome
                    for p in genome.nodes[n].values()
                    if isinstance(p, T) and p is not self and p._shared is self._shared
                ),
                None,
            )

        @property
        def _value_holder(self) -> _SharedValue:
            """The holder of the shared value, unbound instances share one."""
            if self._shared is None:
                # not in a genome: share the value of the unbound instances
                self._shared = unbound
                if unbound.owner is None:
                    unbound.owner = self
            return self._shared

        @property
        def value(self) -> Any:  # (Any: the value depends on the parameter)
            """The value of the wrapped parameter, shared by the owner and the
            others.
            """
            return self._value_holder.parameter.value

        @value.setter
        def value(self, new_value: Any) -> None:
            if self.is_owner:
                self._value_holder.parameter.value = new_value

        @property
        def is_owner(self) -> bool:
            """Tells whether this instance is the owner of the shared value."""
            return self._value_holder.owner is self

        def mutate(self, strength: float = 1.0) -> None:
            """Mutates the shared value, only if this instance is the owner."""
            if self.is_owner:
                self._value_holder.parameter.mutate(strength)

        def is_correct(self, obj: Any) -> bool:
            """Tells whether `obj` is correct for the wrapped parameter."""
            return self._value_holder.parameter.is_correct(obj)

        # NOTE[GX]: fix, only the value was saved, so a checkpoint lost the
        # sigma of a shared float and the symbols of a shared array; now the
        # wrapped parameter saves and restores itself (22-dec-2026)
        def to_json(self) -> dict:
            """The data of the wrapped parameter, as JSON-able data."""
            return self._value_holder.parameter.to_json()

        def from_json(self, data: dict) -> None:
            """Restores the shared value from JSON-able data, only for the
            owner.
            """
            if self.is_owner:
                self._value_holder.parameter.from_json(data)

    T._patch_info(name=f"Shared❬{unbound.parameter.__class__.__name__}❭")
    return T
