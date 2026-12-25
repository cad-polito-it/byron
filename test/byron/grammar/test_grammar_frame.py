# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

# v1.1 / December 2026 / Claude Code (CC)

from collections.abc import Iterator
from unittest.mock import MagicMock, patch

import networkx as nx
import pytest

import byron as byron
import byron.grammar.frame as frame


@pytest.fixture(autouse=True)
def mock_validators() -> Iterator[None]:
    with (
        patch('byron.grammar.frame.check_valid_type', return_value=True),
        patch('byron.grammar.frame.check_valid_types', return_value=True),
        patch('byron.grammar.frame.check_valid_length', return_value=True),
        patch('byron.grammar.frame.cook_selement_list', side_effect=lambda x: tuple(x)),
    ):
        yield


DummyMacro = type('DummyMacro', (frame.Macro,), {})
DummyMacro2 = type('DummyMacro2', (frame.Macro,), {})
DummyFrame = type('DummyFrame', (frame.FrameABC,), {})


@patch('byron.grammar.frame.SE_DIRECTORY', new_callable=set)
class TestAlternative:
    @patch('byron.grammar.frame.rrandom')
    def test_successors_returns_random_choice(self, mock_rrandom: MagicMock, mock_se_dir: MagicMock) -> None:
        mock_rrandom.choice.return_value = DummyMacro

        FrameClass = frame.alternative(alternatives=[DummyFrame, DummyMacro])
        instance = FrameClass()

        assert instance.successors == [DummyMacro]
        mock_rrandom.choice.assert_called_once_with((DummyFrame, DummyMacro))

    @patch('byron.classes.frame.FrameABC._patch_info')
    def test_naming_logic(self, mock_patch_info: MagicMock, mock_se_dir: MagicMock) -> None:
        frame.alternative(alternatives=[DummyFrame], name="MyCustomAlt")
        mock_patch_info.assert_called_with(custom_class_id="MyCustomAlt")

        frame.alternative(alternatives=[DummyFrame])
        mock_patch_info.assert_called_with(name="FrameAlternative#")

    @patch('byron.classes.frame.FrameABC.add_node_check')
    def test_max_instances(self, mock_add_check: MagicMock, mock_se_dir: MagicMock) -> None:
        frame.alternative(alternatives=[DummyFrame], max_instances=5)

        mock_add_check.assert_called_once()
        args, _ = mock_add_check.call_args
        partial_func = args[0]

        assert isinstance(partial_func, frame.partial)
        assert partial_func.func.__name__ == '_check_instances_number'
        assert partial_func.keywords == {'max_instances': 5}


@patch('byron.grammar.frame.SE_DIRECTORY', new_callable=set)
class TestSequence:
    def test_successors_returns_all_elements(self, mock_se_dir: MagicMock) -> None:
        Dummy1, Dummy2 = MagicMock(), MagicMock()

        FrameClass = frame.sequence(seq=[Dummy1, Dummy2])
        instance = FrameClass()

        assert instance.successors == [Dummy1, Dummy2]

    @patch('byron.classes.frame.FrameABC._patch_info')
    def test_naming_logic(self, mock_patch_info: MagicMock, mock_se_dir: MagicMock) -> None:
        Dummy1, Dummy2 = MagicMock(), MagicMock()

        frame.sequence(seq=[Dummy1, Dummy2], name="MySequence")
        mock_patch_info.assert_called_with(custom_class_id="MySequence")

        frame.sequence(seq=[Dummy1])
        mock_patch_info.assert_called_with(name="SingleFrame#")

        frame.sequence(seq=[Dummy1, Dummy2])
        mock_patch_info.assert_called_with(name="FrameSequence#")

    @patch('byron.classes.frame.FrameABC.add_node_check')
    def test_max_instances(self, mock_add_check: MagicMock, mock_se_dir: MagicMock) -> None:
        Dummy1 = MagicMock()

        frame.sequence(seq=[Dummy1, Dummy1], max_instances=10)

        mock_add_check.assert_called_once()
        partial_func = mock_add_check.call_args[0][0]
        assert partial_func.keywords == {'max_instances': 10}


class TestNodeChecks:
    def test_check_out_degree(self) -> None:
        mock_node = MagicMock()
        mock_node.out_degree = 5

        assert frame._check_out_degree(mock_node, min_=0, max_=10) is True
        assert frame._check_out_degree(mock_node, min_=5, max_=6) is True
        assert frame._check_out_degree(mock_node, min_=0, max_=5) is False
        assert frame._check_out_degree(mock_node, min_=6, max_=10) is False

    def test_check_instances_number(self) -> None:
        mock_node = MagicMock()

        class MySElement:
            pass

        target_selement = MySElement()
        mock_node.selement = target_selement

        mock_node.graph = nx.MultiDiGraph()
        mock_node.graph.add_node(1, _selement=MySElement())
        mock_node.graph.add_node(2, _selement=MySElement())
        mock_node.graph.add_node(3, _selement="DifferentType")

        assert frame._check_instances_number(mock_node, max_instances=3) is True
        assert frame._check_instances_number(mock_node, max_instances=2) is True
        assert frame._check_instances_number(mock_node, max_instances=1) is False


# ==========================================
# 2. Tests for bunch() Factory
# ==========================================
@patch('byron.grammar.frame.SE_DIRECTORY', new_callable=set)
class TestBunchFactory:
    @pytest.fixture(autouse=True)
    def mock_dependencies(self) -> Iterator[None]:
        with (
            patch('byron.grammar.frame.check_valid_type', return_value=True),
            patch('byron.grammar.frame.check_valid_types', return_value=True),
            patch('byron.grammar.frame.check_valid_length', return_value=True),
        ):
            yield

    @patch('byron.grammar.frame.syntax_warning_hint')
    @pytest.mark.paranoia
    def test_debug_hints_warnings(self, mock_warning: MagicMock, mock_se_dir: MagicMock) -> None:
        # each hint is one call with a string message, not its exact wording
        frame.bunch(pool=[DummyMacro], size=(2, 3))
        assert mock_warning.call_count == 1
        assert isinstance(mock_warning.call_args.args[0], str)

        frame.bunch(pool=[DummyMacro, DummyMacro], size=1)
        assert mock_warning.call_count == 2
        assert isinstance(mock_warning.call_args.args[0], str)

    def test_mixed_pool_is_a_frame_bunch(self, mock_se_dir: MagicMock) -> None:
        # each macro of a mixed pool becomes a sequence of one macro
        Bunch = frame.bunch(pool=[DummyMacro, DummyFrame], size=1)
        assert issubclass(Bunch, frame.FrameBunch)
        assert all(issubclass(e, frame.FrameABC) for e in Bunch.POOL)

    @patch('byron.classes.frame.FrameABC._patch_info')
    def test_weights_logic(self, mock_patch: MagicMock, mock_se_dir: MagicMock) -> None:
        BunchClass = frame.bunch(pool=[DummyMacro, DummyMacro2], size=1, weights=[3, 1])
        assert BunchClass.POOL == (DummyMacro, DummyMacro, DummyMacro, DummyMacro2)

    @patch('byron.grammar.frame.rrandom')
    @patch('byron.classes.frame.FrameABC._patch_info')
    def test_successors_random_size(
        self, mock_patch: MagicMock, mock_rrandom: MagicMock, mock_se_dir: MagicMock
    ) -> None:
        BunchClass = frame.bunch(pool=[DummyMacro], size=(2, 5))
        instance = BunchClass()

        mock_rrandom.random_int.return_value = 3
        mock_rrandom.choice.return_value = "SelectedNode"

        result = instance.successors

        assert len(result) == 3
        assert result == ["SelectedNode", "SelectedNode", "SelectedNode"]
        mock_rrandom.random_int.assert_called_once_with(2, 5)

    @patch('byron.grammar.frame.rrandom')
    @patch('byron.classes.frame.FrameABC._patch_info')
    def test_successors_fixed_initial_size(
        self, mock_patch: MagicMock, mock_rrandom: MagicMock, mock_se_dir: MagicMock
    ) -> None:
        BunchClass = frame.bunch(pool=[DummyMacro], size=(1, 10, 4))
        instance = BunchClass()

        mock_rrandom.choice.return_value = "Node"

        result = instance.successors

        assert len(result) == 4
        mock_rrandom.random_int.assert_not_called()

    @patch('byron.classes.frame.FrameABC._patch_info')
    def test_naming_logic(self, mock_patch_info: MagicMock, mock_se_dir: MagicMock) -> None:
        frame.bunch(pool=[DummyMacro], size=1, name="MyBunch")
        mock_patch_info.assert_called_with(custom_class_id="MyBunch")

        frame.bunch(pool=[DummyMacro], size=1)
        mock_patch_info.assert_called_with(name="SingleMacro#")

        frame.bunch(pool=[DummyFrame], size=(3, 4))
        mock_patch_info.assert_called_with(name="FrameArray#")

        frame.bunch(pool=[DummyFrame], size=(1, 5))
        mock_patch_info.assert_called_with(name="FrameBunch#")
