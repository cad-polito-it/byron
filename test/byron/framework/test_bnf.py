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

import pytest

import byron as byron
from byron.user_messages import ByronError


def test_bnf():
    production = [[byron.f.SELF]]
    name = "test_bnf"
    frame = byron.f.bnf(production, name)
    assert str(frame) == 'Frame❰test_bnf❱'
    assert byron.tools.names.base_name(str(frame)) == name


@pytest.mark.parametrize('kind', ['sequence', 'alternative', 'bunch', 'bnf'])
def test_a_frame_name_cannot_be_defined_again(kind: str):
    """A second frame with the same name raises, also under -O (M20)."""
    macro = byron.f.macro('x')
    make = {
        'sequence': lambda: byron.f.sequence([macro], name=f'm20_{kind}'),
        'alternative': lambda: byron.f.alternative([macro], name=f'm20_{kind}'),
        'bunch': lambda: byron.f.bunch([macro], name=f'm20_{kind}'),
        'bnf': lambda: byron.f.bnf([[macro]], name=f'm20_{kind}'),
    }[kind]
    make()
    with pytest.raises(ByronError, match='already defined'):
        make()
