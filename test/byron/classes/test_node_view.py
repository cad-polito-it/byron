# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

import dataclasses
from typing import Any

import networkx as nx
import pytest

from byron.classes.node import Node
from byron.classes.node_reference import NodeReference
from byron.classes.node_view import NodeView
from byron.classes.parameter import ParameterABC
from byron.classes.selement import SElement
from byron.classes.value_bag import ValueBag


class MockSElement(SElement):
    def dump(self, value_bag: ValueBag) -> str:
        return "MockDump"


class MockParameter(ParameterABC):
    def __init__(self, value: int) -> None:
        super().__init__()
        self._value = value

    def mutate(self, strength: float = 1.0) -> None:
        pass

    def is_correct(self, obj: Any) -> bool:
        return True


@pytest.fixture
def mock_graph() -> nx.MultiDiGraph:
    G = nx.MultiDiGraph()
    G.add_node(0, _type='Type', _selement=MockSElement(), param=MockParameter(42))
    G.add_node(1, _type='Type', _selement=MockSElement())
    G.add_edge(0, 1, _type='SYNTAX')
    return G


@pytest.fixture
def node_view_instance(mock_graph: nx.MultiDiGraph) -> NodeView:
    return NodeView(NodeReference(mock_graph, Node(0)))


def test_node_view_initialization(mock_graph: nx.MultiDiGraph) -> None:
    nv = NodeView(NodeReference(mock_graph, Node(0)))
    assert isinstance(nv, NodeView)
    assert nv.id == 0


def test_graph_property(node_view_instance: NodeView) -> None:
    assert isinstance(node_view_instance.graph, nx.MultiDiGraph)


def test_id_property(node_view_instance: NodeView) -> None:
    assert node_view_instance.id == 0
    assert type(node_view_instance.id) is int
    # the view prints as a label, its id as a number
    assert f'{node_view_instance}' == 'n0'
    assert f'{node_view_instance.id:04d}' == '0000'


def test_selement_property(node_view_instance: NodeView) -> None:
    assert isinstance(node_view_instance.selement, MockSElement)


def test_type_property(node_view_instance: NodeView) -> None:
    assert node_view_instance.type_ == MockSElement


def test_node_type_property(node_view_instance: NodeView) -> None:
    assert node_view_instance.node_type == 'Type'


def test_path_string_property(node_view_instance: NodeView) -> None:
    assert isinstance(node_view_instance.path_string, str)


def test_node_attributes_property(node_view_instance: NodeView) -> None:
    attributes = node_view_instance.node_attributes
    assert isinstance(attributes, dict)
    assert '_type' in attributes
    assert '_selement' in attributes


def test_p_property(node_view_instance: NodeView) -> None:
    p = node_view_instance.p
    assert isinstance(p, dict)
    assert 'param' in p
    assert p['param'] == 42


def test_tree_property(node_view_instance: NodeView) -> None:
    tree = node_view_instance.tree
    assert isinstance(tree, nx.DiGraph)


def test_parent_property(node_view_instance: NodeView) -> None:
    parent = node_view_instance.parent
    assert isinstance(parent, NodeView)
    assert parent.id == 0


def test_children_property(node_view_instance: NodeView) -> None:
    children = node_view_instance.children
    assert isinstance(children, list)
    for child in children:
        assert isinstance(child, NodeView)


def test_path_property(node_view_instance: NodeView) -> None:
    path = node_view_instance.path
    assert isinstance(path, tuple)
    for node in path:
        assert isinstance(node, NodeView)


def test_out_degree_property(node_view_instance: NodeView) -> None:
    out_degree = node_view_instance.out_degree
    assert isinstance(out_degree, int)


def test_fields_property(node_view_instance: NodeView) -> None:
    fields = node_view_instance.fields
    assert isinstance(fields, list)
    assert 'graph' in fields
    assert 'id' in fields


def test_make_static_method(mock_graph: nx.MultiDiGraph) -> None:
    nv = NodeView.make(mock_graph, 0)
    assert isinstance(nv, NodeView)
    assert nv.id == 0


def test_safe_dump(node_view_instance: NodeView) -> None:
    dumped = node_view_instance.safe_dump
    assert isinstance(dumped, str)
    assert dumped == "MockSElement"


def test_setattr_error_handling(node_view_instance: NodeView) -> None:
    with pytest.raises(dataclasses.FrozenInstanceError):
        node_view_instance.some_attribute = 10


def test_getattr_unknown_property_error_handling(node_view_instance: NodeView) -> None:
    with pytest.raises(AttributeError):
        _ = node_view_instance.unknown_property


if __name__ == "__main__":
    pytest.main()
