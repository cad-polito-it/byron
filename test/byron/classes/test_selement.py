# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

from collections.abc import Iterator

import pytest

from byron.classes.selement import SElement


class TestSElement:
    def test_instantiation(self) -> None:
        element = SElement()
        assert isinstance(element, SElement)

    def test_equality(self) -> None:
        element1 = SElement()
        element2 = SElement()
        assert element1 != element2
        assert element1 == element1

    def test_representation(self) -> None:
        element = SElement()
        expected_repr = f"<SElement at {hex(id(element))}>"
        assert repr(element) == expected_repr

    def test_hash(self) -> None:
        element = SElement()
        assert hash(element) == id(element)

    def test_add_node_check(self) -> None:
        def dummy_check(node: object) -> bool:
            return True

        SElement.add_node_check(dummy_check)
        assert dummy_check in SElement.NODE_CHECKS

    def test_is_valid(self) -> None:
        def always_true_check(node: object) -> bool:
            return True

        SElement.add_node_check(always_true_check)
        element = SElement()
        assert element.is_valid(None) is True


@pytest.fixture
def cleanup_node_checks() -> Iterator[None]:
    yield
    SElement.NODE_CHECKS = []


@pytest.mark.usefixtures("cleanup_node_checks")
class TestSElementWithCleanup(TestSElement):
    pass
