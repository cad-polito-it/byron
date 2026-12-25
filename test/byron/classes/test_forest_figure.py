# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

import networkx as nx
import pytest

from byron.classes._individual_as import forest_figure
from byron.global_symbols import FRAME, FRAMEWORK, MACRO, matplotlib_available


@pytest.mark.skipif(not matplotlib_available, reason="matplotlib is not installed")
def test_forest_draws_siblings_and_trees_in_phenotype_order() -> None:
    """The order of the edges gives that of the drawing, not the ids."""
    import matplotlib.pyplot as plt

    G = nx.MultiDiGraph()
    G.add_node(0, _type=FRAME)
    G.add_nodes_from((1, 2), _type=FRAME)
    # ids 7, 8 and 9 collide in a small set, which lists them as 8, 9, 7
    G.add_nodes_from((7, 8, 9), _type=MACRO)
    for u, v in ((0, 2), (0, 1), (2, 9), (2, 7), (2, 8)):
        G.add_edge(u, v, _type=FRAMEWORK)

    figure = forest_figure(G, {n: 0 for n in G})
    x = {int(t.get_text()): t.get_position()[0] for t in figure.axes[0].texts}
    plt.close(figure)

    assert x[2] < x[1], "trees are not in the order of the children of node zero"
    assert x[9] < x[7] < x[8], "siblings are not in the order of their parent"
