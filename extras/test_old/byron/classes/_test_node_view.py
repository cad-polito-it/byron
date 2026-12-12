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

import networkx as nx
import pytest

import byron as byron


@pytest.fixture
def sample_graph():
    G = nx.MultiDiGraph()
    G.add_node(0, _macro="macro1")
    G.add_node(1, _macro="macro2")
    G.add_edge(0, 1, kind="framework")
    return G


def test_nodeview_properties(sample_graph):
    ref = byron.classes.NodeReference(sample_graph, 0)
    node_view = byron.classes.NodeView(ref)

    assert node_view.genome == sample_graph
    assert node_view.id == 0


def test_nodeview_setattr(sample_graph):
    ref = byron.classes.NodeReference(sample_graph, 0)
    node_view = byron.classes.NodeView(ref)

    with pytest.raises(NotImplementedError):
        node_view.some_attribute = 10


def test_nodeview_getattr_unknown_property(sample_graph):
    ref = byron.classes.NodeReference(sample_graph, 0)
    node_view = byron.classes.NodeView(ref)

    with pytest.raises(KeyError):
        node_view.unknown_property


def test_nodeview_getattr_deprecated_property(sample_graph):
    ref = byron.classes.NodeReference(sample_graph, 0)
    node_view = byron.classes.NodeView(ref)

    with pytest.deprecated_call():
        _ = node_view.G


def test_nodeview_predecessor(sample_graph):
    ref = byron.classes.NodeReference(sample_graph, 1)
    node_view = byron.classes.NodeView(ref)

    assert node_view.parent.id == 0


def test_nodeview_successors(sample_graph):
    ref = byron.classes.NodeReference(sample_graph, 0)
    node_view = byron.classes.NodeView(ref)

    assert len(node_view.children) == 1
    assert node_view.children[0].id == 1


def test_nodeview_links(sample_graph):
    ref = byron.classes.NodeReference(sample_graph, 0)
    node_view = byron.classes.NodeView(ref)

    assert len(node_view.links) == 0


def test_nodeview_name(sample_graph):
    ref = byron.classes.NodeReference(sample_graph, 0)
    node_view = byron.classes.NodeView(ref)

    assert node_view.name == "macro1"


def test_nodeview_path(sample_graph):
    ref = byron.classes.NodeReference(sample_graph, 1)
    node_view = byron.classes.NodeView(ref)

    assert node_view.path == (0, 1)


def test_nodeview_out_degree(sample_graph):
    ref = byron.classes.NodeReference(sample_graph, 0)
    node_view = byron.classes.NodeView(ref)

    assert node_view.out_degree == 1


def test_nodeview_in_degree(sample_graph):
    ref = byron.classes.NodeReference(sample_graph, 1)
    node_view = byron.classes.NodeView(ref)

    assert node_view.in_degree == 1


def test_nodeview_kind_out_degree(sample_graph):
    ref = byron.classes.NodeReference(sample_graph, 0)
    node_view = byron.classes.NodeView(ref)

    assert node_view.out_degree == 1


def test_nodeview_kind_in_degree(sample_graph):
    ref = byron.classes.NodeReference(sample_graph, 1)
    node_view = byron.classes.NodeView(ref)

    assert node_view.framework_in_degree == 1


def test_nodeview_all_edges(sample_graph):
    ref = byron.classes.NodeReference(sample_graph, 1)
    node_view = byron.classes.NodeView(ref)

    assert len(node_view.all_edges) == 1
    assert node_view.all_edges[0] == (0, 1, "framework")
