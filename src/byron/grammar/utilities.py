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

__all__ = ["cook_extra_parameters", "cook_selement_list"]

from collections import abc
from collections.abc import Sequence
from typing import Any

from byron.classes.frame import FrameABC
from byron.classes.macro import Macro
from byron.classes.parameter import ParameterABC
from byron.classes.selement import SElement
from byron.global_symbols import PARANOIA_TYPE_ERROR, PARANOIA_VALUE_ERROR
from byron.grammar.macro import MaybeMacro, as_macro, macro
from byron.user_messages import check_valid_type, check_valid_types


def cook_selement_list(raw_se_list: Sequence[type[SElement | ParameterABC] | MaybeMacro]) -> list[type[SElement]]:
    """Cooks a list of elements, turning strings into macros."""
    assert check_valid_type(raw_se_list, abc.Sequence)

    cooked_se_list = list()
    for e in raw_se_list:
        assert isinstance(e, str) or check_valid_types(e, FrameABC, Macro, ParameterABC, subclass=True)
        if isinstance(e, str):
            e = as_macro(e)  # NOTE[GX]: a fixed macro named Auto#n (20-dec-2026)
        elif issubclass(e, ParameterABC):
            e = macro("{p}", p=e)
        cooked_se_list.append(e)

    return cooked_se_list


# NOTE[GX]: the keyword arguments of a frame factory that start with `_` are
# extra parameters, as in `macro()`; the others were silently ignored
# (20-dec-2026)
def cook_extra_parameters(extra_parameters: dict | None, kwargs: dict[str, Any]) -> dict:
    """Merges the extra parameters of a frame factory with its keywords.

    The keyword arguments that a factory does not name in its signature reach
    it in `kwargs`: those starting with `_` are extra parameters, e.g.,
    `sequence([...], _order=1)`, just as `extra_parameters={'_order': 1}`.

    Parameters
    ----------
    extra_parameters :
        The dictionary given as `extra_parameters`, or `None`.
    kwargs :
        The unexpected keyword arguments of the factory.

    Returns
    -------
    A new dictionary with the extra parameters from both sources.
    """
    assert all(k.startswith('_') for k in kwargs), (
        f"{PARANOIA_TYPE_ERROR}: unexpected keyword argument"
        + f" {next(k for k in kwargs if not k.startswith('_'))!r}:"
        + " expected an extra parameter, whose name starts with '_'"
    )
    assert not set(extra_parameters or dict()) & set(kwargs), (
        f"{PARANOIA_VALUE_ERROR}: extra parameter"
        + f" {sorted(set(extra_parameters or dict()) & set(kwargs))[0]!r} given twice:"
        + " expected it either as a keyword or in 'extra_parameters'"
    )
    # under -O, the keywords that are not extra parameters are still dropped
    return dict(extra_parameters or dict()) | {k: v for k, v in kwargs.items() if k.startswith('_')}
