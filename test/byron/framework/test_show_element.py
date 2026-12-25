# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

import warnings
from pathlib import Path
from unittest.mock import MagicMock, patch

import networkx as nx
import pytest

import byron as byron
from byron.classes.frame import FrameABC
from byron.classes.parameter import ParameterABC
from byron.framework.show_element import (
    Individual,
    _generate_random_individual,
    as_forest,
    as_lgp,
    as_text,
    estimate_size,
)
from byron.global_symbols import FRAME, LINK, MACRO

DummyParam = type('DummyParam', (ParameterABC,), {})
DummySElement = type('DummySElement', (FrameABC,), {})


class TestShowElement:
    # ==========================================
    # 1. Tests for estimate_size
    # ==========================================
    @patch('byron.framework.show_element._generate_random_individual')
    def test_estimate_size_bytes(self, mock_gen: MagicMock, capsys: pytest.CaptureFixture[str]) -> None:
        mock_ind = MagicMock(spec=Individual)
        mock_ind.size = 500

        mock_gen.return_value = mock_ind

        estimate_size(DummySElement)

        captured = capsys.readouterr()
        assert "≈500B" in captured.out

    @patch('byron.framework.show_element._generate_random_individual')
    def test_estimate_size_kib(self, mock_gen: MagicMock, capsys: pytest.CaptureFixture[str]) -> None:
        mock_ind = MagicMock(spec=Individual)
        mock_gen.return_value = mock_ind

        mock_ind.size = 2048
        estimate_size(DummySElement)
        assert "≈2KiB" in capsys.readouterr().out

        mock_ind.size = 5242880
        estimate_size(DummySElement)
        assert "≈5MiB" in capsys.readouterr().out

    # ==========================================
    # 2. Tests for Visualizers (as_lgp, as_forest)
    # ==========================================
    @patch('byron.framework.show_element.notebook_mode', False)
    def test_as_lgp_file_mode(self) -> None:
        mock_ind = MagicMock(spec=Individual)
        mock_ind.as_lgp.return_value = "saved_to_file"

        result = as_lgp(mock_ind)

        mock_ind.as_lgp.assert_called_once_with('byron_lgp.svg', numbers=False)
        assert result == "saved_to_file"

    @patch('byron.framework.show_element.notebook_mode', True)
    def test_as_forest_notebook_mode(self) -> None:
        mock_ind = MagicMock(spec=Individual)
        mock_ind.as_forest.return_value = "notebook_display"

        result = as_forest(mock_ind)

        mock_ind.as_forest.assert_called_once_with(numbers=False)
        assert result == "notebook_display"

    # ==========================================
    # 3. Tests for as_text
    # ==========================================
    @patch('byron.framework.show_element.notebook_mode', False)
    @patch('byron.framework.show_element.DEFAULT_EXTRA_PARAMETERS', {})
    @patch('byron.framework.show_element.DEFAULT_OPTIONS', {})
    def test_as_text_with_individual(self) -> None:
        mock_ind = MagicMock(spec=Individual)
        mock_ind.dump.return_value = "DUMP_TEXT"
        mock_ind.canonic_representation = mock_ind

        from byron.framework.show_element import NODE_ZERO

        mock_ind.genome.nodes = {NODE_ZERO: {}}

        result = as_text(mock_ind, node_info=True)

        mock_ind.dump.assert_called_once_with({'$dump_node_info': True})
        assert result == "DUMP_TEXT"

    @patch('byron.framework.show_element._generate_random_individual')
    @patch('byron.framework.show_element.macro')
    def test_as_text_with_parameter(self, mock_macro: MagicMock, mock_gen: MagicMock) -> None:
        mock_ind = MagicMock(spec=Individual)
        mock_ind.dump.return_value = "PARAM_DUMP"
        mock_ind.canonic_representation = mock_ind

        from byron.framework.show_element import NODE_ZERO

        mock_ind.genome.nodes = {NODE_ZERO: {}}
        mock_gen.return_value = mock_ind

        as_text(DummyParam)

        mock_macro.assert_called_once()
        mock_gen.assert_called_once()

    def test_as_text_invalid_type(self) -> None:
        with pytest.raises(NotImplementedError):
            as_text("InvalidString")

    # ==========================================
    # 4. Tests for _generate_random_individual
    # ==========================================
    @patch('byron.framework.show_element.rrandom')
    @patch('byron.framework.show_element.random_individual')
    def test_generate_random_individual(self, mock_random_ind: MagicMock, mock_rrandom: MagicMock) -> None:
        mock_rrandom.state = "OLD_STATE"

        mock_instance = MagicMock(spec=Individual)
        mock_random_ind.side_effect = [[], [mock_instance]]

        result = _generate_random_individual(DummySElement, seed=99)

        assert result == mock_instance
        mock_rrandom.seed.assert_called_once_with(99)
        assert mock_rrandom.state == "OLD_STATE"
        assert mock_random_ind.call_count == 2


def test_as_text_numbers_the_nodes_canonically() -> None:
    """The numbers do not grow from a call to the next, as in `as_forest`.

    `as_text` used to dump the raw ids, which come from a global counter.
    """

    sub = byron.f.sequence(['proc_st {_node}:', byron.f.bunch(['A', 'B'], size=2), 'end'])
    call = byron.f.macro('CALL {p}', p=byron.f.global_reference(sub, creative_zeal=1.0))
    program = byron.f.bunch([call], size=2)
    with patch('byron.framework.show_element.notebook_mode', False):
        first = as_text(program, node_info=False)
        second = as_text(program, node_info=False)
    assert first == second
    # the nodes are numbered from n0 in the order of the phenotype
    assert 'CALL n' in first


def test_as_lgp_does_not_warn() -> None:
    from byron.user_messages.messaging import ByronKnownBugWarning

    mock_ind = MagicMock(spec=Individual)
    with patch('byron.framework.show_element.notebook_mode', True):
        with warnings.catch_warnings():
            warnings.simplefilter('error', ByronKnownBugWarning)
            as_lgp(mock_ind)
    mock_ind.as_lgp.assert_called_once_with(numbers=False)


def _lgp_individual() -> Individual:
    """An individual with global references and frame parameters."""
    sub = byron.f.sequence(['proc_st {_node}:', byron.f.bunch(['A', 'B'], size=2), 'end'])
    call = byron.f.macro('CALL {p}', p=byron.f.global_reference(sub, creative_zeal=1.0))
    expr = byron.f.sequence(['x', byron.f.bunch(['+ 1', '* 2'], size=2)])
    use = byron.f.macro('y = {e}', e=byron.f.frame_parameter(expr))
    return _generate_random_individual(byron.f.bunch([call, use], size=4), seed=1).canonic_representation


def test_lgp_columns() -> None:
    """One column per tree hung from node zero; references land on macros."""

    individual = _lgp_individual()
    G, T = individual.G, individual.structure_tree
    columns, links = individual._lgp_columns()

    heads = [v for _, v in T.edges(0)]
    assert len(columns) == len(heads)
    for head, column in zip(heads, columns):
        macros = [n for n in nx.dfs_preorder_nodes(T, head) if G.nodes[n]['_type'] == MACRO]
        assert column == macros
        # the canonic ids follow the phenotype
        assert column == sorted(column)

    # every reference ends on a macro, the first one of its target frame
    raw = [(u, v) for u, v, k in G.edges(data='_type') if k == LINK]
    assert any(G.nodes[v]['_type'] == FRAME for _, v in raw)
    for u, v in raw:
        first = next(n for n in nx.dfs_preorder_nodes(T, v) if G.nodes[n]['_type'] == MACRO)
        assert (u, first) in links
    assert all(G.nodes[v]['_type'] == MACRO for _, v in links)
    assert len(links) == len(set(links))


def test_as_lgp_saves_a_file(tmp_path: Path) -> None:
    matplotlib = pytest.importorskip('matplotlib')
    matplotlib.use('Agg')

    filename = tmp_path / 'lgp.svg'
    _lgp_individual().as_lgp(str(filename))
    assert filename.stat().st_size > 0


def _node_info_program() -> type:
    return byron.f.sequence(['first', byron.f.bunch(['A', 'B'], size=2), 'last'])


@pytest.mark.parametrize(
    ('option', 'node_info', 'expected'),
    [
        (False, None, False),
        (True, None, True),
        (True, False, False),
        (False, True, True),
    ],
)
def test_as_text_follows_dump_node_info(option: bool, node_info: bool | None, expected: bool) -> None:
    """`node_info` wins; without it, `$dump_node_info` decides."""

    with (
        patch('byron.framework.show_element.notebook_mode', False),
        patch.dict('byron.global_symbols.DEFAULT_OPTIONS'),
    ):
        byron.f.set_global_option('$dump_node_info', option)
        text = as_text(_node_info_program(), node_info=node_info)
    assert ('🖋' in text) == expected


def test_as_text_follows_extra_parameters() -> None:
    with patch('byron.framework.show_element.notebook_mode', False):
        text = as_text(_node_info_program(), extra_parameters={'$dump_node_info': True})
    assert '🖋' in text
