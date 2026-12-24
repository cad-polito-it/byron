# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

import pytest

import byron as byron


def test_uncanonize_name() -> None:
    assert byron.tools.names.base_name('Jake❰Elwood❱') == 'Elwood'
    assert byron.tools.names.base_name('Jake❬Elwood❭') == 'Elwood'
    assert byron.tools.names.base_name('Jake<Elwood>') == 'Elwood'
    assert byron.tools.names.base_name('Jake❰Elwood#42❱') == 'Elwood'
    assert byron.tools.names.base_name('Jake❬Elwood#42❭') == 'Elwood'
    assert byron.tools.names.base_name('Jake<Elwood#42>') == 'Elwood'

    assert byron.tools.names.base_name('Jake❰Elwood❱', keep_number=True) == 'Elwood'
    assert byron.tools.names.base_name('Jake❬Elwood❭', keep_number=True) == 'Elwood'
    assert byron.tools.names.base_name('Jake<Elwood>', keep_number=True) == 'Elwood'
    assert byron.tools.names.base_name('Jake❰Elwood#42❱', keep_number=True) == 'Elwood#42'
    assert byron.tools.names.base_name('Jake❬Elwood#42❭', keep_number=True) == 'Elwood#42'
    assert byron.tools.names.base_name('Jake<Elwood#42>', keep_number=True) == 'Elwood#42'

    with pytest.raises(ValueError):
        byron.tools.names.base_name('Jake❰Elwood>')
