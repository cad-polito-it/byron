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

from byron import classes, ea, framework, logging, operators, profiles, sys, user_messages  # noqa: F401
from byron import classes as C  # noqa: F401
from byron import evaluator_ as evaluator  # noqa: F401
from byron import fitness_ as fit  # noqa: F401
from byron import fitness_ as fitness  # noqa: F401
from byron import framework as f  # noqa: F401
from byron import operators as op  # noqa: F401
from byron.classes.node import NODE_ZERO  # noqa: F401
from byron.ea import checkpoint  # noqa: F401
from byron.fitness_log import *  # noqa: F403
from byron.global_symbols import *  # noqa: F403
from byron.logging import setup_logger  # noqa: F401
from byron.profiles import current_profile  # noqa: F401
from byron.randy import rrandom  # noqa: F401
from byron.registry import *  # noqa: F403
from byron.sys import SYSINFO as sysinfo  # noqa: F401
from byron.tools.graph import fasten_subtree_parameters  # noqa: F401
from byron.tools.providers import *  # noqa: F403
from byron.user_messages.messaging import ByronFriendlyWarning, ByronKnownBugWarning, logger  # noqa: F401

#############################################################################
# Patch names to ease debugging and visualization

# noinspection PyUnresolvedReferences

#############################################################################
# Welcome!


def welcome(level: int | str = logging.INFO) -> bool | None:  # (None: notebook mode returns nothing)
    v, d = __version__.rsplit(".", maxsplit=1)
    # the symbol © in the text shown; __copyright__ keeps (c)
    copyright_ = __copyright__.replace('(c)', '©')
    __welcome__ = (
        f'[bold]This is Byron v{v} "[italic]{__codename__}[/italic]" ({d} @ {__date__})[/]\n'
        + f"[bold]{copyright_}[/]"
    )

    if notebook_mode:
        # NOTE[CC]: show the portrait of Lord Byron beside the text, as HTML
        # (20-dec-2026)
        from html import escape

        from IPython.display import HTML, display

        from byron._portrait import PORTRAIT_PNG_BASE64

        text = (
            f'<b>This is Byron v{escape(v)} "<i>{escape(__codename__)}</i>" ({escape(d)} @ {escape(__date__)})</b>'
            + f'<br><b>{escape(copyright_)}</b>'
        )
        display(
            HTML(
                '<div style="display: flex; align-items: center; gap: 1em;">'
                + f'<img src="data:image/png;base64,{PORTRAIT_PNG_BASE64}" alt="Lord Byron"'
                + ' style="height: 64px; border-radius: 8px;">'
                + f'<div style="font-family: monospace;">{text}</div></div>'
            )
        )
    else:
        from sys import stderr, stdout

        stderr.flush()
        stdout.flush()
        lines = __welcome__.split("\n")
        for m in lines:
            # stars: ⚝ ⭐// feathers: 🖋
            # user_messages.logger.log(level, f"🖋: {m}")
            logging.log(level, "%s", m)
        stderr.flush()
        stdout.flush()
        return True


#############################################################################
# Welcome
# if main_process and not notebook_mode:
#     welcome(logging.INFO)

#############################################################################
# Warnings

# NOTE[CC]: the warnings on the missing optional packages moved to
# profiles._package_warnings, shown in the profiles 'notebook' and 'debug'
# only (19-dec-2026)

#############################################################################
# Profile

# A plain 'import byron' applies the profile 'auto'; 'from byron.debug import
# byron' and the like apply theirs after it, see byron.profiles
profiles.apply_profile('auto')
