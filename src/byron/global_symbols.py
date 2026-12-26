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

__all__ = [
    'ATTRIBUTE_PROVIDERS',
    'ATTRIBUTE_SELEMENT',
    'ATTRIBUTE_SHARED',
    'ATTRIBUTE_SIGNATURE',
    'BYRON_TAG',
    'DEFAULT_EXTRA_PARAMETERS',
    'DEFAULT_OPTIONS',
    'FITNESS_FUNCTION',
    'FRAME',
    'FRAME_IS_ALTERNATIVE',
    'FRAME_IS_BNF',
    'FRAME_IS_MACRO_BUNCH',
    'FRAME_IS_SEQUENCE',
    'GENETIC_OPERATOR',
    'LINK',
    'LOGGING_DEBUG',
    'LOGGING_ERROR',
    'LOGGING_INFO',
    'LOGGING_WARNING',
    'LOG_LAPSES',
    'MACRO',
    'PARANOIA_SYSTEM_ERROR',
    'PARANOIA_TYPE_ERROR',
    'PARANOIA_VALUE_ERROR',
    'SE_DIRECTORY',
    'STRIPPED_PARAMETERS',
    'SYNTAX',
    '__author__',
    '__codename__',
    '__copyright__',
    '__date__',
    '__version__',
    'debug_mode',
    'joblib_available',
    'main_process',
    'matplotlib_available',
    'notebook_mode',
    'paranoia_mode',
    'psutil_available',
    'scipy_available',
    'test_mode',
]

import logging
import multiprocessing
import sys
from collections import defaultdict

__version__ = "0.8a2.dev2"
__date__ = "25-12-2026"
__codename__ = "Don Juan"
__author__ = "Giovanni Squillero and Alberto Tonda"
__copyright__ = "Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda"

################################################################################
# Auto-detected "modes"

test_mode = 'pytest' in sys.modules
main_process = multiprocessing.current_process().name == "MainProcess"

# NOTE[GX]: a notebook is detected through get_ipython alone: a module named
# 'jupyter' in sys.modules, e.g., imported by a plain script, no longer turns
# on the notebook mode (18-dec-2026)
try:
    # get_ipython is a builtin only under IPython; a notebook kernel, on
    # Jupyter or Colab, runs a ZMQInteractiveShell or a subclass of it
    _shell = get_ipython()  # ty: ignore[unresolved-reference]
except NameError:
    notebook_mode = False
else:
    notebook_mode = any(c.__name__ == 'ZMQInteractiveShell' for c in type(_shell).__mro__)
    del _shell

joblib_available = False
try:
    import joblib  # noqa: F401 (availability check only)

    joblib_available = True
except ModuleNotFoundError:
    pass

matplotlib_available = False
try:
    import matplotlib  # noqa: F401 (availability check only)

    matplotlib_available = True
except ModuleNotFoundError:
    pass

psutil_available = False
try:
    import psutil  # noqa: F401 (availability check only)

    psutil_available = True
except ModuleNotFoundError:
    pass

# scipy needs numpy, so it implies numpy too
scipy_available = False
try:
    import numpy  # noqa: F401 (availability check only)
    import scipy  # noqa: F401 (availability check only)

    scipy_available = True
except ModuleNotFoundError:
    pass

debug_mode = __debug__


#############################################################################
# PARANOID MODE


def _check_assert() -> bool:
    """Enables the paranoia mode when asserts are executed."""
    global paranoia_mode
    paranoia_mode = True
    return True


paranoia_mode = False
assert _check_assert()

################################################################################
# "Global" constants

LOGGING_DEBUG = logging.DEBUG
LOGGING_INFO = logging.INFO
LOGGING_WARNING = logging.WARNING
LOGGING_ERROR = logging.ERROR

# NODE_ZERO = Node(0) defined in class.node
ATTRIBUTE_PROVIDERS = '_providers'
ATTRIBUTE_SELEMENT = '_selement'
ATTRIBUTE_SHARED = '_shared'  # the values of the shared parameters of a genome
ATTRIBUTE_SIGNATURE = '_signature'  # digest of the grammar, see byron.g.signature
BYRON_TAG = 'To have joy, one must share it'
FITNESS_FUNCTION = 'fitness_function'
FRAME_IS_ALTERNATIVE = 'alternative'
FRAME_IS_BNF = 'bunch'
FRAME_IS_MACRO_BUNCH = 'bunch'
FRAME_IS_SEQUENCE = 'sequence'
GENETIC_OPERATOR = 'genetic_operator'
LINK = 'link'
# NOTE[GX]: was `FRAMEWORK`; the edges of the syntactic tree (25-dec-2026)
SYNTAX = 'syntax'
FRAME = 'frame'
MACRO = 'macro'
PARANOIA_SYSTEM_ERROR = 'SystemError (paranoia check)'
PARANOIA_TYPE_ERROR = 'TypeError (paranoia check)'
PARANOIA_VALUE_ERROR = 'ValueError (paranoia check)'

DEFAULT_OPTIONS = {
    '$dump_node_info': False,
    '$dump_header': True,  # see Individual.create_phenotype
    '$stripped': False,  # see STRIPPED_PARAMETERS
    '$checkpoint_file': 'checkpoint_{generation}.json',  # see byron.ea.Checkpointer
}
DEFAULT_EXTRA_PARAMETERS = {
    '_comment': ';',
    '_label': '{_node}:\n',
    '_text_before_macro': '',
    '_text_after_macro': '\n',
    '_text_before_frame': '',
    '_text_after_frame': '',
    '_text_before_node': '',
    '_text_after_node': '',
}

# what the option $stripped forces in Individual.create_phenotype, over the
# defaults, the population and the caller; declared by a frame or a macro, it
# applies to its subtree, and the extra parameters it, or an element below,
# sets still win
STRIPPED_PARAMETERS = {
    '$dump_header': False,
    '$dump_node_info': False,
    '_text_after_macro': '',
}

LOG_LAPSES = defaultdict(float)

################################################################################

assert "SE_DIRECTORY" not in globals(), f"{PARANOIA_SYSTEM_ERROR}: SElement Directory already initialized"
SE_DIRECTORY = set()
assert "SE_DIRECTORY" in globals(), f"{PARANOIA_SYSTEM_ERROR}: SElement Directory not initialized"
