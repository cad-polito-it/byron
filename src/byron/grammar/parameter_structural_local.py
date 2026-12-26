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

from functools import cache

from byron.classes.parameter import ParameterLocalReferenceABC
from byron.global_symbols import PARANOIA_VALUE_ERROR, SE_DIRECTORY
from byron.randy import rrandom
from byron.tools.graph import get_siblings
from byron.user_messages import ByronOperatorFailure

__all__ = ["local_reference"]


@cache
def _local_reference(
    backward: bool = True, self_loop: bool = True, forward: bool = True
) -> type[ParameterLocalReferenceABC]:
    """Creates a structural parameter referencing a sibling node.

    Parameters
    ----------
    backward : bool
        Whether the parameter may reference a preceding sibling.
    self_loop : bool
        Whether the parameter may reference its own node.
    forward : bool
        Whether the parameter may reference a following sibling.

    Returns
    -------
    type[ParameterLocalReferenceABC]
        The new parameter class.
    """

    class T(ParameterLocalReferenceABC):  # NOTE[GX]: was ParameterStructuralABC (22-dec-2026)
        """The local reference class built by `_local_reference`."""

        __slots__ = []  # Preventing the automatic creation of __dict__

        BACKWARD = backward
        SELF_LOOP = self_loop
        FORWARD = forward

        @property
        def potential_targets(self) -> list[int]:
            """The siblings that can be the target of the parameter."""
            siblings = get_siblings(self._node_reference)
            i = siblings.index(self._node_reference.node)
            r = list()
            if T.BACKWARD:
                r += siblings[:i]
            if T.SELF_LOOP:
                r += [siblings[i]]
            if T.FORWARD:
                r += siblings[i + 1 :]
            return r

        def mutate(self, strength: float = 1.0) -> None:
            """Mutates the target among the potential ones."""
            assert self.is_fastened, f"{PARANOIA_VALUE_ERROR}: node is unfastened"

            pt = self.potential_targets
            if not pt:
                raise ByronOperatorFailure

            if strength == 1 or self.value is None:
                self.value = rrandom.choice(pt, None)
            else:
                self.value = rrandom.choice(pt, pt.index(self.value), strength=strength)

    T._patch_info(
        name=f"LocalReference[{'<' if backward else '≮'}{'=' if self_loop else '≠'}{'>' if forward else '≯'}]"
    )

    assert T not in SE_DIRECTORY, f"{PARANOIA_VALUE_ERROR}: Can't add {T}: already in SE_DIRECTORY"
    SE_DIRECTORY.add(T)
    return T


def local_reference(backward: bool = True, loop: bool = True, forward: bool = True) -> type[ParameterLocalReferenceABC]:
    """Returns a local reference parameter class.

    Parameters
    ----------
    backward, loop, forward
        Whether the target may be a previous sibling, the node itself,
        or a following sibling.
    """
    # TODO: Add checks
    return _local_reference(bool(backward), bool(loop), bool(forward))
