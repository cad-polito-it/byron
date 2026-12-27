# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

# v1.1 / December 2026 / Claude Code (CC)
# v1.2 / December 2026 / Claude Code (CC)

import os
import sys
from collections import defaultdict
from collections.abc import Iterator

import pytest

# NOTE[GX]: the output must not depend on the terminal of who runs the tests:
# a fixed width and no colors, set before Rich creates its consoles; the
# subprocesses of the tests inherit both (25-dec-2026)
# NOTE[GX]: pytest reads COLUMNS too, and drew for 200 columns on any terminal:
# keep the user's COLUMNS, to give its reporter the real width (27-dec-2026)
USER_COLUMNS = os.environ.get('COLUMNS', '')
os.environ.pop('FORCE_COLOR', None)
os.environ.update(COLUMNS='200', TTY_COMPATIBLE='0')


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption("--all", action="store_true", default=False, help="run all tests (including 'avoidable' ones)")


def pytest_configure(config: pytest.Config) -> None:
    config.addinivalue_line("markers", "avoidable: mark test as avoidable (require --all)")
    config.addinivalue_line("markers", "paranoia: test of the paranoia checks, expected to fail under -O and -OO")
    # the EAs save checkpoints only when asked, and refuse to start if one
    # exists: with no default name, `checkpoint_file=True` saves nothing, and
    # tests that check checkpoints name their own files
    from byron.global_symbols import DEFAULT_OPTIONS

    DEFAULT_OPTIONS['$checkpoint_file'] = None
    # import byron skips setting up its logging when the root logger has a
    # handler, as it has under pytest once the tests are collected: the tests
    # of the logging expect Byron's handlers
    import byron

    byron.setup_logger()


def pytest_sessionstart(session: pytest.Session) -> None:
    # the reporter has not written its header yet, and stdout is no longer
    # captured, as it is while this file is loaded
    width = int(USER_COLUMNS) if USER_COLUMNS.isdecimal() else 0
    if not width:
        try:
            width = os.get_terminal_size(sys.__stdout__.fileno()).columns
        except (AttributeError, ValueError, OSError):  # not a terminal
            width = 80
    session.config.get_terminal_writer().fullwidth = width


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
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
def restore_registry() -> Iterator[None]:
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
def individuals() -> Iterator[defaultdict]:
    _individuals = defaultdict(list)
    yield _individuals


def reset_operator_statistics() -> None:
    """Resets the statistics of all built-in genetic operators.

    The statistics are global and steer the operator selection of `simple_ea`,
    so a run is reproducible only if they are reset first (see known bug M12).
    """
    from byron.registry import Statistics
    from byron.status import get_operators

    for operator in get_operators():
        operator.stats = Statistics()
