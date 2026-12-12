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
# v1 / January 2024 / Squillero (GX)

from typing import Any

import networkx as nx
import pytest

import byron
from byron.classes.parameter import NodeReference, ParameterABC, ParameterStructuralABC


class ConcreteParameter(ParameterABC):
    def __init__(self):
        super().__init__()
        self._value = 0

    def mutate(self, strength: float = 1.0) -> None:
        self._value += strength

    def is_correct(self, obj: Any) -> bool:
        return isinstance(obj, (int, float))


@pytest.fixture
def simple_graph():
    G = nx.MultiDiGraph()
    G.add_node(1)
    G.add_node(2)
    return G


@pytest.fixture
def node_reference(simple_graph):
    return NodeReference(simple_graph, 1)


class TestParameterStructuralABC:
    def test_init(self):
        param = ParameterStructuralABC()
        assert param._node_reference is None

    def test_fasten(self, node_reference):
        param = ParameterStructuralABC()
        param.fasten(node_reference)
        assert param._node_reference == node_reference

    def test_unfasten(self, node_reference):
        param = ParameterStructuralABC()
        param.fasten(node_reference)
        param.unfasten()
        assert param._node_reference is None

    def test_is_fastened(self, node_reference):
        param = ParameterStructuralABC()
        assert not param.is_fastened
        param.fasten(node_reference)
        assert param.is_fastened

    def test_value_getter_fastened(self, node_reference, simple_graph):
        param = ParameterStructuralABC()
        param.fasten(node_reference)
        simple_graph.add_edge(1, 2, key=param.key, _type='LINK')
        assert param.value == 2

    def test_value_getter_unfastened(self):
        param = ParameterStructuralABC()
        if byron.paranoia_mode:
            with pytest.raises(AssertionError):
                _ = param.value

    def test_value_setter(self, node_reference, simple_graph):
        param = ParameterStructuralABC()
        param.fasten(node_reference)
        param.value = 2
        assert param.value == 2
        assert (1, 2, param.key) in simple_graph.edges(keys=True)


def test_ParameterABC():
    parameter_abc = ConcreteParameter()
    parameter_abc.value = 5

    assert parameter_abc.key is not None
    assert parameter_abc.value == 5

    parameter_abc2 = ConcreteParameter()
    parameter_abc2.value = 5

    assert parameter_abc != parameter_abc2

    assert isinstance(parameter_abc, ConcreteParameter) and parameter_abc.value == parameter_abc2.value
