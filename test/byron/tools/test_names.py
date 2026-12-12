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

import pytest

import byron as byron


def test_uncanonize_name():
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
