# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

from typing import Any

import networkx as nx
import pytest

import byron
from byron.classes.parameter import NodeReference, ParameterABC, ParameterStructuralABC


class ConcreteParameter(ParameterABC):
    def __init__(self) -> None:
        super().__init__()
        self._value = 0

    def mutate(self, strength: float = 1.0) -> None:
        self._value += strength

    def is_correct(self, obj: Any) -> bool:
        return isinstance(obj, (int, float))


@pytest.fixture
def simple_graph() -> nx.MultiDiGraph:
    G = nx.MultiDiGraph()
    G.add_node(1)
    G.add_node(2)
    return G


@pytest.fixture
def node_reference(simple_graph: nx.MultiDiGraph) -> NodeReference:
    return NodeReference(simple_graph, 1)


class TestParameterStructuralABC:
    def test_init(self) -> None:
        param = ParameterStructuralABC()
        assert param._node_reference is None

    def test_fasten(self, node_reference: NodeReference) -> None:
        param = ParameterStructuralABC()
        param.fasten(node_reference)
        assert param._node_reference == node_reference

    def test_unfasten(self, node_reference: NodeReference) -> None:
        param = ParameterStructuralABC()
        param.fasten(node_reference)
        param.unfasten()
        assert param._node_reference is None

    def test_is_fastened(self, node_reference: NodeReference) -> None:
        param = ParameterStructuralABC()
        assert not param.is_fastened
        param.fasten(node_reference)
        assert param.is_fastened

    def test_value_getter_fastened(self, node_reference: NodeReference, simple_graph: nx.MultiDiGraph) -> None:
        param = ParameterStructuralABC()
        param.fasten(node_reference)
        simple_graph.add_edge(1, 2, key=param.key, _type='LINK')
        assert param.value == 2

    def test_value_getter_unfastened(self) -> None:
        param = ParameterStructuralABC()
        if byron.paranoia_mode:
            with pytest.raises(AssertionError):
                _ = param.value

    def test_value_setter(self, node_reference: NodeReference, simple_graph: nx.MultiDiGraph) -> None:
        param = ParameterStructuralABC()
        param.fasten(node_reference)
        param.value = 2
        assert param.value == 2
        assert (1, 2, param.key) in simple_graph.edges(keys=True)


def test_ParameterABC() -> None:
    parameter_abc = ConcreteParameter()
    parameter_abc.value = 5

    assert parameter_abc.key is not None
    assert parameter_abc.value == 5

    parameter_abc2 = ConcreteParameter()
    parameter_abc2.value = 5

    assert parameter_abc != parameter_abc2

    assert isinstance(parameter_abc, ConcreteParameter) and parameter_abc.value == parameter_abc2.value
