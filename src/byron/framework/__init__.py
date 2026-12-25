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

"""
Factories and functions to create the framework for the individuals.

Notes:
    * As the framework is composed of classes, its functions are class
      factories: they return classes, not objects.
    * Macro, parameter and reference factories are cached, thus multiple calls
      with equal or equivalent arguments return the `same` class, i.e. Python
      operator ``is`` returns ``True``. Values of different types are never
      equivalent: ``1``, ``1.0`` and ``True`` give different classes. Frame
      factories (``sequence``, ``alternative``, ``bunch``, ``bnf``) and
      ``make_shared_parameter`` create a new class at each call.
"""

from byron.classes.readymade_frames import SELF as SELF
from byron.classes.readymade_macros import Info as Info
from byron.classes.readymade_macros import MacroZero as MacroZero

from .bnf import bnf as bnf
from .defaults import set_global_option as set_global_option
from .defaults import set_global_parameter as set_global_parameter
from .framework import FrameLike as FrameLike
from .framework import alternative as alternative
from .framework import as_frame as as_frame
from .framework import bunch as bunch
from .framework import sequence as sequence
from .macro import MaybeMacro as MaybeMacro
from .macro import as_macro as as_macro
from .macro import macro as macro
from .parameter import array_parameter as array_parameter
from .parameter import as_parameter as as_parameter
from .parameter import choice_parameter as choice_parameter
from .parameter import counter_parameter as counter_parameter
from .parameter import float_array_parameter as float_array_parameter
from .parameter import float_parameter as float_parameter
from .parameter import integer_parameter as integer_parameter
from .parameter_structural_global import frame_parameter as frame_parameter
from .parameter_structural_global import global_reference as global_reference
from .parameter_structural_local import local_reference as local_reference
from .shared import make_shared_parameter as make_shared_parameter
from .show_element import as_forest as as_forest
from .show_element import as_lgp as as_lgp
from .show_element import as_text as as_text
from .show_element import estimate_size as estimate_size
from .signature import GrammarSignature as GrammarSignature
from .signature import signature as signature
