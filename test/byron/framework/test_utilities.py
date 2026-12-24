# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

from collections.abc import Iterator
from unittest.mock import MagicMock, patch

import pytest

import byron as byron
import byron.framework.utilities as utilities
from byron.classes.frame import FrameABC
from byron.classes.macro import Macro
from byron.classes.parameter import ParameterABC
from byron.framework.framework import cook_selement_list


class DummyParam(ParameterABC):
    pass


class DummyMacro(Macro):
    pass


class DummyFrame(FrameABC):
    pass


class TestCookSElementList:
    @pytest.fixture(autouse=True)
    def mock_validators(self) -> Iterator[None]:
        with (
            patch('byron.framework.framework.check_valid_type', return_value=True),
            patch('byron.framework.framework.check_valid_types', return_value=True),
        ):
            yield

    @patch('byron.framework.utilities.as_macro')
    def test_string_conversion(self, mock_as_macro: MagicMock) -> None:
        mock_as_macro.return_value = "MockedStringClass"

        result = cook_selement_list(["hello_world"])

        mock_as_macro.assert_called_once_with("hello_world")
        assert result == ["MockedStringClass"]

    @patch('byron.framework.utilities.macro')
    def test_parameter_conversion(self, mock_macro: MagicMock) -> None:

        mock_macro.return_value = "MockedParamClass"

        result = cook_selement_list([DummyParam])

        mock_macro.assert_called_once_with("{p}", p=DummyParam)
        assert result == ["MockedParamClass"]

    @patch('byron.framework.utilities.macro')
    def test_passthrough_elements(self, mock_macro: MagicMock) -> None:

        result = cook_selement_list([DummyMacro, DummyFrame])

        mock_macro.assert_not_called()
        assert result == [DummyMacro, DummyFrame]

    @patch('byron.framework.utilities.as_macro')
    @patch('byron.framework.utilities.macro')
    def test_mixed_list(self, mock_macro: MagicMock, mock_as_macro: MagicMock) -> None:

        mock_as_macro.return_value = "CookedString"
        mock_macro.return_value = "CookedParam"

        raw_list = ["text", DummyParam, DummyFrame]

        result = cook_selement_list(raw_list)

        mock_as_macro.assert_called_once_with("text")
        mock_macro.assert_called_once_with("{p}", p=DummyParam)

        assert result == ["CookedString", "CookedParam", DummyFrame]
