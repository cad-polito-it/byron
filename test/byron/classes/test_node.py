# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

import networkx as nx
import pytest

from byron.classes.node import NODE_ZERO, Node


def test_node_initialization() -> None:
    node = Node()
    assert isinstance(node, Node)


def test_node_uniqueness() -> None:
    node1 = Node()
    node2 = Node()
    assert node1 != node2


def test_node_creation() -> None:
    node1 = Node()
    node2 = Node()
    assert node1 != node2, "Nodes should have unique IDs"


def test_node_specific_id() -> None:
    specific_id = 5
    node = Node(specific_id)
    assert node == specific_id, "Node ID should match the specified ID"


def test_node_zero() -> None:
    assert NODE_ZERO == 0, "NODE_ZERO should be equal to 0"


def test_reset_labels() -> None:
    G = nx.MultiDiGraph()
    G.add_nodes_from([NODE_ZERO, 1, 2, 3])
    Node.reset_labels(G)
    for node in G.nodes:
        if node != NODE_ZERO:
            assert isinstance(node, Node), "All nodes except NODE_ZERO should be instances of Node"
        else:
            assert node == NODE_ZERO, "NODE_ZERO should remain unchanged"


def test_relabel_to_canonic_form() -> None:
    G = nx.MultiDiGraph()
    G.add_nodes_from([1, 2, 3])
    new_G = Node.relabel_to_canonic_form(G)
    expected_labels = [Node(i) for i in range(len(G.nodes))]
    assert sorted(new_G.nodes) == expected_labels, "Nodes should be relabeled to canonic form"


@pytest.fixture
def sample_graph() -> nx.MultiDiGraph:
    G = nx.MultiDiGraph()
    G.add_nodes_from([1, 2, 3])
    return G


def test_relabel_to_canonic_form_with_sample_graph(sample_graph: nx.MultiDiGraph) -> None:
    new_G = Node.relabel_to_canonic_form(sample_graph)
    for i, node in enumerate(new_G.nodes):
        # The nodes should be labeled starting from 0
        assert node == Node(i), f"Node should be labeled as Node({i})"
