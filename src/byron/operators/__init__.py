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

#############################################################################
# HISTORY
# v1 / June 2023 / Squillero (GX)

# NOTE: not sorted on purpose: the order of the imports is the order in which
# the operators are defined and registered, which drives the random choices of
# the EAs (the order of each `__all__` does not matter)
from .initializers import generate_individual as generate_individual, random_individual as random_individual  # noqa: I001
from .mutations import (
    add_macro_to_bunch as add_macro_to_bunch,
    remove_macro_from_bunch as remove_macro_from_bunch,
    shuffle_frame as shuffle_frame,
    shuffle_macrobunch as shuffle_macrobunch,
    macro_alternative_mutation as macro_alternative_mutation,
    frame_alternative_mutation as frame_alternative_mutation,
    parameter_alternative_mutation as parameter_alternative_mutation,
    parameter_mutation_integer as parameter_mutation_integer,
    parameter_mutation_float as parameter_mutation_float,
    parameter_mutation_array as parameter_mutation_array,
    parameter_mutation_float_array as parameter_mutation_float_array,
    parameter_mutation_choice as parameter_mutation_choice,
    parameter_mutation_shared as parameter_mutation_shared,
    parameter_mutation_structural as parameter_mutation_structural,
    parameter_mutation_local_reference as parameter_mutation_local_reference,
    parameter_mutation_global_reference as parameter_mutation_global_reference,
    parameter_mutation_frame as parameter_mutation_frame,
    parameter_mutation_any as parameter_mutation_any,
)
from .macro_bunch_xovers import (
    macro_bunch_one_cut_different_any as macro_bunch_one_cut_different_any,
    macro_bunch_one_cut_different_approx_1 as macro_bunch_one_cut_different_approx_1,
    macro_bunch_one_cut_different_approx_2 as macro_bunch_one_cut_different_approx_2,
    macro_bunch_one_cut_different_exact as macro_bunch_one_cut_different_exact,
    macro_bunch_one_cut_equal_any as macro_bunch_one_cut_equal_any,
    macro_bunch_one_cut_equal_approx_1 as macro_bunch_one_cut_equal_approx_1,
    macro_bunch_one_cut_equal_approx_2 as macro_bunch_one_cut_equal_approx_2,
    macro_bunch_one_cut_equal_exact as macro_bunch_one_cut_equal_exact,
    macro_bunch_swap_any as macro_bunch_swap_any,
    macro_bunch_swap_approx_1 as macro_bunch_swap_approx_1,
    macro_bunch_swap_approx_2 as macro_bunch_swap_approx_2,
    macro_bunch_swap_exact as macro_bunch_swap_exact,
    macro_bunch_two_cut_any as macro_bunch_two_cut_any,
    macro_bunch_two_cut_approx_1 as macro_bunch_two_cut_approx_1,
    macro_bunch_two_cut_approx_2 as macro_bunch_two_cut_approx_2,
    macro_bunch_two_cut_exact as macro_bunch_two_cut_exact,
    macro_bunch_uniform_any as macro_bunch_uniform_any,
    macro_bunch_uniform_approx_1 as macro_bunch_uniform_approx_1,
    macro_bunch_uniform_approx_2 as macro_bunch_uniform_approx_2,
    macro_bunch_uniform_exact as macro_bunch_uniform_exact,
)
from .frame_xovers import (
    swap_frame_any as swap_frame_any,
    swap_frame_approx_1 as swap_frame_approx_1,
    swap_frame_approx_2 as swap_frame_approx_2,
    swap_frame_exact as swap_frame_exact,
)
