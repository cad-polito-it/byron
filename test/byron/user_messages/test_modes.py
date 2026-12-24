# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

import sys

import byron as byron


def test_test_mode() -> None:
    assert byron.test_mode == ("pytest" in sys.modules)


def test_notebook_mode() -> None:
    assert byron.notebook_mode == False


def test_debug_mode() -> None:
    assert byron.debug_mode == __debug__
