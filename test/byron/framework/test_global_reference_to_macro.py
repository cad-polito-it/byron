# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""Tests of the global references whose target is a macro: new targets are
created only in a bunch that can hold them."""

from unittest.mock import MagicMock, patch

import pytest

import byron
from byron.classes import NodeReference
from byron.classes.node import NODE_ZERO
from byron.operators.initializers import generate_individual
from byron.tools.graph import get_successors
from byron.user_messages import ByronError


def test_new_variables_are_created_in_the_bunch() -> None:
    variable = byron.f.macro('decl_a {_node}', _label='')
    use = byron.f.macro('use_a {v}', v=byron.f.global_reference(variable, creative_zeal=1))
    declarations = byron.f.bunch([variable], size=(1, 10))
    top_frame = byron.f.sequence([declarations, byron.f.bunch([use], size=(4, 8))])
    byron.rrandom.seed(42)
    grown = 0
    for _ in range(20):
        individual = generate_individual(top_frame=top_frame)
        G = individual.genome
        # nothing but the body hangs from node zero
        assert len(get_successors(NodeReference(G, NODE_ZERO))) == 1
        hosts = [n for n in G if isinstance(G.nodes[n]['_selement'], declarations)]
        assert len(hosts) == 1
        declared = set(get_successors(NodeReference(G, hosts[0])))
        assert {n for n in G if G.nodes[n]['_selement'].__class__ == variable} == declared
        grown += len(declared) > 1
    assert grown > 0, "no variable was ever created"


# every attempt fails by design, so the abort rate of the unrolling is
# expected to be high
@pytest.mark.filterwarnings('ignore::byron.user_messages.messaging.ByronPerformanceWarning')
def test_full_bunch_is_a_failure() -> None:
    variable = byron.f.macro('decl_b {_node}', _label='')
    use = byron.f.macro('use_b {v}', v=byron.f.global_reference(variable, creative_zeal=1.0))
    top_frame = byron.f.sequence([byron.f.bunch([variable], size=1), byron.f.bunch([use], size=3)])
    byron.rrandom.seed(42)
    with pytest.raises(ByronError):
        generate_individual(top_frame=top_frame, max_attempts=50)


@pytest.mark.filterwarnings('ignore::byron.user_messages.messaging.ByronPerformanceWarning')
def test_no_bunch_is_a_failure() -> None:
    variable = byron.f.macro('decl_c {_node}', _label='')
    use = byron.f.macro('use_c {v}', v=byron.f.global_reference(variable, creative_zeal=1))
    top_frame = byron.f.sequence([byron.f.bunch([use], size=3)])
    byron.rrandom.seed(42)
    with pytest.raises(ByronError):
        generate_individual(top_frame=top_frame, max_attempts=50)


@pytest.mark.paranoia
def test_first_macro_on_a_macro_is_rejected() -> None:
    variable = byron.f.macro('decl_d {_node}', _label='')
    with pytest.raises(AssertionError):
        byron.f.global_reference(variable, first_macro=True)


@patch('byron.framework.parameter_structural_global.syntax_warning_hint')
@pytest.mark.paranoia
def test_hint_until_a_bunch_can_hold_the_macro(mock_hint: MagicMock) -> None:
    variable = byron.f.macro('decl_e {_node}', _label='')
    use = byron.f.macro('use_e {v}', v=byron.f.global_reference(variable, creative_zeal=1))
    assert mock_hint.call_count == 1
    assert isinstance(mock_hint.call_args.args[0], str)  # a friendly hint, not its wording
    # the bunch may come later: then the hint is gone, and everything works
    declarations = byron.f.bunch([variable], size=(1, 5))
    byron.f.global_reference(variable, creative_zeal=1)
    assert mock_hint.call_count == 1
    top_frame = byron.f.sequence([declarations, byron.f.bunch([use], size=3)])
    byron.rrandom.seed(42)
    individual = generate_individual(top_frame=top_frame)
    assert len(get_successors(NodeReference(individual.genome, NODE_ZERO))) == 1
