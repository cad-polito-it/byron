###################################|###|####################################
#   _____                          |   |                                   #
#  |  __ \--.--.----.-----.-----.  |===|  This file is part of Byron, an   #
#  |  __ <  |  |   _|  _  |     |  |___|  evolutionary source-code fuzzer. #
#  |____/ ___  |__| |_____|__|__|   ).(   Version 0.8a1 "Don Juan"         #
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

__all__ = ["random_individual"]

from byron.classes.frame import FrameABC
from byron.classes.individual import *
from byron.operators.graph_tools import *
from byron.registry import *
from byron.user_messages import *


@genetic_operator(num_parents=None)
def random_individual(top_frame: type[FrameABC]) -> list[Individual]:
    """Generates a valid random individual from the top frame.

    Unrolls `top_frame` into a new individual, retrying until the result is
    valid.

    Parameters
    ----------
    top_frame : type[FrameABC]
        The frame type to unroll.

    Returns
    -------
    list[Individual]
        A list containing one new individual.
    """

    while True:
        new_individual = Individual(top_frame)
        try:
            if unroll_individual(new_individual, top_frame) is not None:
                return [new_individual]
        except ByronOperatorFailure:
            pass
