# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

import byron


def test_framework() -> None:
    assert 'framework' == byron.FRAMEWORK


def test_link() -> None:
    assert 'link' == byron.LINK


def test_node_zero() -> None:
    assert 0 == byron.NODE_ZERO
