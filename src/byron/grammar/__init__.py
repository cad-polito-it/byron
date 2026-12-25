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

# NOTE[CC]: was the package `byron.framework`, alias `byron.f`; the rules are
# the grammar, and what they generate a syntactic tree (25-dec-2026)

"""
Factories and functions to create the grammar of the individuals.

The grammar is the set of rules, i.e., constraints and checks, that tells
which programs can be generated. An individual is a syntactic tree generated
from it, its genotype; the text of the tree is its phenotype.

Notes:
    * As the grammar is composed of classes, its functions are class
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
from .frame import FrameLike as FrameLike
from .frame import alternative as alternative
from .frame import as_frame as as_frame
from .frame import bunch as bunch
from .frame import sequence as sequence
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
