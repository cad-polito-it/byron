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

__all__ = ['set_global_option', 'set_global_parameter']

import re
from typing import Any

import byron.global_symbols  # noqa: F401
from byron.global_symbols import DEFAULT_EXTRA_PARAMETERS, DEFAULT_OPTIONS, PARANOIA_VALUE_ERROR


def set_global_parameter(key: str, value: Any) -> None:
    r"""Sets the global default for a grammar parameter

    Parameter names always start with an underscore. The values of `_label`
    and of all the `_text_*` parameters are format strings, filled like the text
    of a macro with ``str.format()``: they may contain variables (e.g.,
    ``"This is {_node}"``), and literal braces must be doubled. The other values
    are written as they are. Parameters may be modified locally in `SElements`
    (`Macros` and `Frames`) with a keyword argument, e.g., ``_foo='bar'``, or,
    in frames, ``extra_parameters={'_foo': 'bar'}``.

    *   `_comment`: What is recognized as the beginning of a *line comment*
        (default ``';'``)
    *   `_label`: Dumped before the node if the node is the target of some
        structural parameters (default ``'{_node}:\n'`),
    *   `_text_before_node`: Dumped before all nodes (default ``''``)
    *   `_text_after_node`: Dumped after all nodes (default ``''``)
    *   `_text_before_macro`: Dumped before a node that encodes a macro (default
        ``''``)
    *   `_text_after_macro`: Dumped after a node that encodes a macro (default
        ``'\n'``)
    *   `_text_before_frame`: Dumped before a node that encodes a frame (default
        ``''``)
    *   `_text_after_frame`: Dumped after a node that encodes a frame (default
        ``''``)

    See `byron.DEFAULT_EXTRA_PARAMETERS` for the complete list of default
    parameters.
    """
    assert re.fullmatch(r'_[a-z_0-9]+', key), f"{PARANOIA_VALUE_ERROR}: Invalid key name {key}"
    DEFAULT_EXTRA_PARAMETERS[key] = value


def set_global_option(key: str, value: Any) -> None:
    r"""Sets the global default for a grammar option

    Option names always start with a dollar ``$``. They are boolean. The default
    for options is ``False``.

    *   `$dump_node_info`: Dump after each node a valid *line comment* with some
        information (useful for debug)
    *   `$dump_header`: Dump the header line written by node 0,
        ``; Automagically written by Byron…`` (default ``True``)
    *   `$stripped`: Dump the bare program, forcing the values of
        `byron.STRIPPED_PARAMETERS`: no header, no node information, and
        nothing after the macros (default ``False``); the extra parameters
        declared in the frames and macros still win. A frame may also declare
        it in its own ``extra_parameters``, to strip its subtree (and the
        header, if it is the top frame)
    *   `$checkpoint_file`: The checkpoint the EAs save at each generation
        (default ``'checkpoint_{generation}.json'``: a file per generation,
        deleting the previous one); not a boolean, but a file name, a
        template of the symbols of `byron.ea.CHECKPOINT_SYMBOLS`, or None for
        no checkpoints

    See `byron.DEFAULT_OPTIONS` for the complete list of default options.
    """

    assert re.fullmatch(r'\$[a-z_0-9]+', key), f"{PARANOIA_VALUE_ERROR}: Invalid option name {key}"
    DEFAULT_OPTIONS[key] = value
