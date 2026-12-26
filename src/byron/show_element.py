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

# NOTE[GX]: was `byron.grammar.show_element`, reached as `byron.g.*`: these
# show individuals and elements, they are not part of the grammar
# (26-dec-2026)
__all__ = ['as_forest', 'as_lgp', 'as_text', 'estimate_size']

import byron.status  # noqa: F401
from byron.classes.individual import Individual
from byron.classes.node import NODE_ZERO
from byron.classes.parameter import ParameterABC
from byron.classes.selement import SElement
from byron.global_symbols import DEFAULT_EXTRA_PARAMETERS, DEFAULT_OPTIONS, notebook_mode
from byron.grammar.macro import macro
from byron.operators.initializers import random_individual
from byron.randy import rrandom


# TODO[GX]: remove performance warnings during all as_* and simply giveup after
# some 1,000 failures (20-dec-2026)
def as_text(
    element: Individual | type[SElement],
    *,
    seed: int | None = 42,
    node_info: bool | None = None,
    extra_parameters: dict | None = None,
) -> str | None:
    """Dumps a random instance of an element as text.

    Parameters
    ----------
    element
        An individual, or the element to instantiate.
    seed
        Seed of the random draws, `None` for no seeding.
    node_info
        Whether to prefix the lines with the node information.
    extra_parameters
        Parameters that override the default ones used by the dump.
    """
    if isinstance(element, type) and issubclass(element, ParameterABC):
        # the name comes from the class: a frame parameter is a string in the
        # bag of a dump
        frame = macro(
            str(element).replace('{', '{{').replace('}', '}}')
            + '\n'
            + '• {p1}\n'
            + '• {p2}\n'
            + '• {p3}\n'
            + '• {p4}\n'
            + '• {p5}\n'
            + '• {p6}\n'
            + '• {p7}\n'
            + '• {p8}\n',
            p1=element,
            p2=element,
            p3=element,
            p4=element,
            p5=element,
            p6=element,
            p7=element,
            p8=element,
        )
        node_info = False
        individual = _generate_random_individual(frame, seed=seed)
    elif isinstance(element, type) and issubclass(element, SElement):
        individual = _generate_random_individual(element, seed=seed)
    elif isinstance(element, Individual):
        individual = element
    else:
        raise NotImplementedError(f"{__name__}.as_text({element!r})")

    individual = individual.canonic_representation

    if extra_parameters is None:
        extra_parameters = dict()
    parameters = DEFAULT_EXTRA_PARAMETERS | DEFAULT_OPTIONS | extra_parameters
    if node_info is not None:
        parameters['$dump_node_info'] = node_info
    individual.genome.nodes[NODE_ZERO]['$omit_from_dump'] = True
    dump = individual.create_phenotype(parameters, real_nodes=True)
    del individual.genome.nodes[NODE_ZERO]['$omit_from_dump']

    if notebook_mode:
        print(dump)
        return None
    else:
        return dump


def as_lgp(
    element: Individual | type[SElement],
    *,
    seed: int | None = 42,
    numbers: bool = False,
) -> None:
    """Shows a random instance of an element as a linear genetic program."""
    if isinstance(element, Individual):
        individual = element
    else:
        individual = _generate_random_individual(element, seed=seed)
    if notebook_mode:
        return individual.as_lgp(numbers=numbers)
    else:
        return individual.as_lgp('byron_lgp.svg', numbers=numbers)


def as_forest(
    element: Individual | type[SElement],
    *,
    seed: int | None = 42,
    numbers: bool = False,
) -> None:
    """Shows a random instance of an element as a forest."""
    if isinstance(element, Individual):
        individual = element
    else:
        individual = _generate_random_individual(element, seed=seed)
    if notebook_mode:
        return individual.as_forest(numbers=numbers)
    else:
        return individual.as_forest('byron_forest.svg', numbers=numbers)


def estimate_size(
    element: Individual | type[SElement],
    *,
    seed: int | None = 42,
) -> None:
    """Estimates the size of a random instance of an element."""
    if isinstance(element, Individual):
        individual = element
    else:
        individual = _generate_random_individual(element, seed=seed)
    size = individual.size
    bp = ['', 'Ki', 'Mi', 'Gi', 'Ti', 'Pi', 'Ei', 'Zi']
    i = 0
    while size > 1024:
        i += 1
        size /= 1024
    print(f"≈{size:.0f}{bp[i]}B")


def _generate_random_individual(
    frame: type[SElement],
    *,
    seed: int | None = 42,
) -> Individual:
    """Returns a random individual, restoring the state of the generator."""
    rrandom_state = rrandom.state
    rrandom.seed(seed)

    random_individuals: list[Individual] = []
    while not random_individuals:
        random_individuals = random_individual(frame)

    rrandom.state = rrandom_state
    return random_individuals[0]
