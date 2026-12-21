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

__all__ = ['group_parameters_on_macro']

from collections import defaultdict
from collections.abc import Sequence

from byron.classes.individual import Individual
from byron.classes.parameter import ParameterABC
from byron.classes.selement import SElement
from byron.tools.selector import select_nodes


def group_parameters_on_macro(
    individuals: Sequence[Individual], *, parameter_type: type[ParameterABC] | None = None
) -> dict[type[SElement], dict[Individual, list[ParameterABC]]]:
    """Groups the parameters of some individuals by macro type.

    Parameters
    ----------
    individuals : Sequence[Individual]
        The individuals to scan.
    parameter_type : type[ParameterABC] | None
        If given, only parameters of this type are considered.

    Returns
    -------
    dict
        A dictionary `{selement_class: {individual: [parameters]}}`, without
        empty entries.
    """

    if parameter_type is None:
        parameter_type = ParameterABC
    groups: defaultdict[type[SElement], defaultdict[Individual, list[ParameterABC]]] = defaultdict(
        lambda: defaultdict(list)
    )
    for ind in individuals:
        G = ind.genome
        for node in select_nodes(G, parameter=parameter_type, include_zero=True, order='genome'):
            groups[type(G.nodes[node]['_selement'])][ind].extend(
                [p for p in G.nodes[node].values() if isinstance(p, parameter_type)]
            )
    # remove entries with empty values
    cleaned = {path: {p: v for p, v in values.items() if v} for path, values in groups.items()}
    return {k: v for k, v in cleaned.items() if v}
