# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

from unittest.mock import MagicMock, patch

import pytest

import byron as byron
from byron.classes.parameter import ParameterABC
from byron.framework.macro import _check_parameters, _macro, macro

DummyParamClass = type('DummyParamClass', (ParameterABC,), {})


class TestMacro:
    # ==========================================
    # 1. Tests for _check_parameters
    # ==========================================
    def test_check_parameters(self) -> None:
        mock_node_view = MagicMock()

        valid_param = MagicMock()
        valid_param.value = 42
        valid_param.is_correct.return_value = True

        invalid_param = MagicMock()
        invalid_param.is_correct.return_value = False

        mock_node_view.node_attributes = {'v': valid_param, '_hidden': invalid_param, '%special': invalid_param}

        assert _check_parameters(mock_node_view) is True
        valid_param.is_correct.assert_called_once_with(42)
        invalid_param.is_correct.assert_not_called()

        mock_node_view.node_attributes['v2'] = invalid_param
        assert _check_parameters(mock_node_view) is False

    # ==========================================
    # 2. Tests for _macro (Class Builder)
    # ==========================================
    @patch('byron.classes.macro.Macro._patch_info')
    @patch('byron.classes.macro.Macro.add_node_check')
    def test_macro_builder(self, mock_add_check: MagicMock, mock_patch_info: MagicMock) -> None:

        M_text = _macro(text="Hello", macro_parameters=(), extra_parameters=(), types=())
        assert M_text.TEXT == "Hello"
        assert M_text.PARAMETERS == {}
        mock_patch_info.assert_called_with(name='Fixed#')

        M_user = _macro(
            text="Hello {v}",
            macro_parameters=(('v', DummyParamClass),),
            extra_parameters=(('_color', 'red'),),
            types=(str,),
        )
        assert M_user.PARAMETERS == {'v': DummyParamClass}
        assert M_user.EXTRA_PARAMETERS == {'_color': 'red'}
        mock_patch_info.assert_called_with(name='User#')

        mock_add_check.assert_called_with(_check_parameters)

    # ==========================================
    # 3. Tests for macro (Router)
    # ==========================================
    @patch('byron.classes.macro.Macro.is_name_valid', return_value=True)
    def test_macro_router(self, mock_is_name_valid: MagicMock) -> None:

        M = macro("Test {b} {a}", b=DummyParamClass, _extra2="foo", a=DummyParamClass, _extra1="bar")

        assert list(M.PARAMETERS.keys()) == ['a', 'b']
        assert list(M.EXTRA_PARAMETERS.keys()) == ['_extra1', '_extra2']

        assert M.PARAMETERS['a'] == DummyParamClass
        assert M.EXTRA_PARAMETERS['_extra1'] == 'bar'

    @patch('byron.classes.macro.Macro.is_name_valid', return_value=False)
    @pytest.mark.paranoia
    def test_macro_invalid_name(self, mock_is_name_valid: MagicMock) -> None:
        with pytest.raises(AssertionError, match="invalid parameter name"):
            macro("Test {1invalid}", **{'1invalid': DummyParamClass})


def test_macro_tells_types_of_extra_parameters_apart() -> None:
    """Equal extra parameters of different types give different classes.

    The untyped cache returned the class of `_w=1` for `_w=1.0`.
    """
    assert byron.f.macro('w={_w}', _w=1) is byron.f.macro('w={_w}', _w=1)
    assert byron.f.macro('w={_w}', _w=1) is not byron.f.macro('w={_w}', _w=1.0)
    assert isinstance(byron.f.macro('w={_w}', _w=1.0).EXTRA_PARAMETERS['_w'], float)
