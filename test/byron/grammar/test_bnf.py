# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

# v1.1 / December 2026 / Claude Code (CC)

import pytest

import byron as byron
from byron.user_messages import ByronError


def test_bnf() -> None:
    production = [[byron.g.SELF]]
    name = "test_bnf"
    frame = byron.g.bnf(production, name)
    assert str(frame) == 'Frame❰test_bnf❱'
    assert byron.tools.names.base_name(str(frame)) == name


@pytest.mark.parametrize('kind', ['sequence', 'alternative', 'bunch', 'bnf'])
def test_a_frame_name_cannot_be_defined_again(kind: str) -> None:
    """A second frame with the same name raises, also under -O (M20)."""
    macro = byron.g.macro('x')
    make = {
        'sequence': lambda: byron.g.sequence([macro], name=f'm20_{kind}'),
        'alternative': lambda: byron.g.alternative([macro], name=f'm20_{kind}'),
        'bunch': lambda: byron.g.bunch([macro], name=f'm20_{kind}'),
        'bnf': lambda: byron.g.bnf([[macro]], name=f'm20_{kind}'),
    }[kind]
    make()
    with pytest.raises(ByronError, match='already defined'):
        make()
