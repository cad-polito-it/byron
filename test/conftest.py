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
# v1.1 / December 2026 / Claude Code (CC)
# v1.2 / December 2026 / Claude Code (CC)

from collections import defaultdict

import pytest


def pytest_addoption(parser):
    parser.addoption("--all", action="store_true", default=False, help="run all tests (including 'avoidable' ones)")


def pytest_configure(config):
    config.addinivalue_line("markers", "avoidable: mark test as avoidable (require --all)")
    config.addinivalue_line("markers", "paranoia: test of the paranoia checks, expected to fail under -O and -OO")
    # the EAs save a checkpoint by default, and refuse to start if one exists:
    # tests that check checkpoints name their own files
    from byron.global_symbols import DEFAULT_OPTIONS

    DEFAULT_OPTIONS['$checkpoint_file'] = None
    # import byron skips setting up its logging when the root logger has a
    # handler, as it has under pytest once the tests are collected: the tests
    # of the logging expect Byron's handlers
    import byron

    byron.setup_logger()


def pytest_collection_modifyitems(config, items):
    from byron.global_symbols import paranoia_mode

    if not config.getoption("--all"):
        skip_avoidable = pytest.mark.skip(reason="need --all option to run")
        for item in items:
            if "avoidable" in item.keywords:
                item.add_marker(skip_avoidable)
    if not paranoia_mode:
        # the paranoia checks are asserts, off under -O and -OO: a test of
        # them fails there, which is expected; a non-strict xfail reports it
        # as such, and a test that passes is reported as XPASS
        expected = pytest.mark.xfail(strict=False, reason="paranoia check, off under -O and -OO")
        for item in items:
            if item.get_closest_marker("paranoia"):
                item.add_marker(expected)


@pytest.fixture(autouse=True)
def restore_registry():
    """Forgets the operators and fitness functions a test registers.

    The EAs use every registered operator (see known bug H4, fixed), so an
    operator defined inside a test, e.g. one that always aborts, would be
    used by the runs of the tests that follow.
    """
    from byron import registry

    operators, functions = dict(registry.GENETIC_OPERATORS), dict(registry.FITNESS_FUNCTIONS)
    yield
    registry.GENETIC_OPERATORS.clear()
    registry.GENETIC_OPERATORS.update(operators)
    registry.FITNESS_FUNCTIONS.clear()
    registry.FITNESS_FUNCTIONS.update(functions)


@pytest.fixture(scope='module')
def individuals():
    _individuals = defaultdict(list)
    yield _individuals


def reset_operator_statistics() -> None:
    """Resets the statistics of all built-in genetic operators.

    The statistics are global and steer the operator selection of `simple_ea`,
    so a run is reproducible only if they are reset first (see known bug M12).
    """
    from byron.registry import Statistics
    from byron.sys import get_operators

    for operator in get_operators():
        operator.stats = Statistics()
