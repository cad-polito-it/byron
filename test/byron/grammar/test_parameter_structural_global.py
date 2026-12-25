# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

from unittest.mock import MagicMock, patch

import networkx as nx
import pytest

import byron
from byron.classes.node_reference import NodeReference
from byron.classes.node_view import NodeView
from byron.classes.parameter import ParameterStructuralABC
from byron.global_symbols import MACRO

# ==============================================================================
# ایمپورت‌های کاملاً استاندارد از فایل parameter_structural_global
# ==============================================================================
from byron.grammar.parameter_structural_global import (
    NODE_ZERO,
    ByronOperatorFailure,
    _global_reference,
    global_reference,
)
from byron.tools.graph import get_node_parameters, get_syntactic_tree, set_successors_order

TARGET_MODULE = 'byron.grammar.parameter_structural_global'


class TestGlobalReferenceFactory:
    def setup_method(self) -> None:
        _global_reference.cache_clear()

    # ==========================================
    # part1
    # ==========================================
    @patch(f'{TARGET_MODULE}.ParameterGlobalReferenceABC._patch_info')
    def test_class_naming_and_caching(self, mock_patch_info: MagicMock) -> None:
        cls1 = _global_reference(target_frame="MyMacro", first_macro=True, creative_zeal=0)
        mock_patch_info.assert_called_with(name="GlobalReference['MyMacro']")

        class DummyMacro:
            pass

        _cls2 = _global_reference(target_frame=DummyMacro, first_macro=True, creative_zeal=0)
        mock_patch_info.assert_called_with(name=f"GlobalReference[{DummyMacro}]")

        cls3 = _global_reference(target_frame="MyMacro", first_macro=True, creative_zeal=0)
        assert cls1 is cls3

    @pytest.mark.paranoia
    def test_wrapper_function_validation(self) -> None:
        global_reference("Target", creative_zeal=1)
        global_reference("Target", creative_zeal=0.5)

        with pytest.raises(AssertionError, match="invalid creative zeal"):
            global_reference("Target", creative_zeal=1.5)

    # ==========================================
    # part2
    # ==========================================
    def test_get_potential_targets_filtering(self) -> None:
        # a real genome: the targets are the macros inside the target frame,
        # in the order of the node ids; the frame itself is left out
        inner = byron.g.sequence([byron.g.macro('a'), byron.g.macro('b')], name='TargetFrame')
        use = byron.g.macro('use {r}', r=global_reference('TargetFrame', first_macro=False, creative_zeal=0))
        top = byron.g.sequence([inner, use, inner])
        individual = byron.op.generate_individual(top)  # the genome dies with it
        G = individual.genome
        reference = next(p for _, p in get_node_parameters(G) if isinstance(p, ParameterStructuralABC))

        expected = sorted(
            n
            for n in G
            if G.nodes[n]['_type'] == MACRO
            and any(nv.type_ == 'TargetFrame' for nv in NodeView(NodeReference(G, n)).path)
        )
        assert len(expected) == 4
        assert reference.get_potential_targets(get_syntactic_tree(G)) == expected

    def test_first_macro_is_the_first_of_the_phenotype(self) -> None:
        # once the macros of an instance are reordered, as when an operator
        # puts a new macro at its head, the first macro is the first in the
        # phenotype, no longer the one with the smallest id
        inner = byron.g.sequence([byron.g.macro('a'), byron.g.macro('b')], name='FirstMacroFrame')
        use = byron.g.macro('use {r}', r=global_reference('FirstMacroFrame', first_macro=True, creative_zeal=0))
        top = byron.g.sequence([inner, use])
        individual = byron.op.generate_individual(top)  # the genome dies with it
        G = individual.genome
        reference = next(p for _, p in get_node_parameters(G) if isinstance(p, ParameterStructuralABC))
        (frame,) = [n for n in G if G.nodes[n]['_type'] != MACRO and NodeView(NodeReference(G, n)).type_ == inner]
        a, b = G.successors(frame)
        assert reference.get_potential_targets(get_syntactic_tree(G)) == [a]
        set_successors_order(NodeReference(G, frame), [b, a])
        assert reference.get_potential_targets(get_syntactic_tree(G)) == [b]

    # ==========================================
    # part3 (Mutate)
    # ==========================================
    @patch(f'{TARGET_MODULE}.get_syntactic_tree')
    @patch(f'{TARGET_MODULE}.provide_tags')
    @patch(f'{TARGET_MODULE}.rrandom')
    def test_mutate_standard_choice(
        self, mock_rrandom: MagicMock, mock_provide: MagicMock, mock_get_structure: MagicMock
    ) -> None:
        cls = _global_reference(creative_zeal=0)
        mock_self = MagicMock()
        mock_self.is_fastened = True
        mock_self.value = 1

        mock_self._node_reference.graph = nx.DiGraph()
        mock_self._node_reference.graph.add_node(NODE_ZERO, _typepath=[])

        mock_self.get_potential_targets.return_value = [1, 2, 3]
        mock_rrandom.choice.return_value = 2

        cls.mutate(mock_self)

        mock_rrandom.choice.assert_called_with([2, 3])
        assert mock_self.value == 2

    @patch(f'{TARGET_MODULE}.get_syntactic_tree')
    @patch(f'{TARGET_MODULE}.provide_tags')
    @patch(f'{TARGET_MODULE}.unroll_selement')
    @patch(f'{TARGET_MODULE}.initialize_subtree')
    def test_mutate_create_new_target(
        self, mock_init: MagicMock, mock_unroll: MagicMock, mock_provide: MagicMock, mock_get_structure: MagicMock
    ) -> None:
        cls = _global_reference(creative_zeal=1)
        mock_self = MagicMock()
        mock_self.is_fastened = True
        mock_self.value = None

        G = nx.DiGraph()
        G.add_node(NODE_ZERO, _typepath=[])
        mock_self._node_reference.graph = G

        mock_new_node = MagicMock()
        mock_new_node.node = 99
        mock_unroll.return_value = mock_new_node

        mock_self.get_potential_targets.side_effect = [[], [99]]

        with patch(f'{TARGET_MODULE}.rrandom') as mock_rrandom:
            mock_rrandom.choice.side_effect = [None, 99]

            cls.mutate(mock_self)

            assert G.has_edge(NODE_ZERO, 99)
            mock_init.assert_called_once_with(mock_new_node)
            assert mock_self.value == 99

    @patch(f'{TARGET_MODULE}.get_syntactic_tree')
    @patch(f'{TARGET_MODULE}.provide_tags')
    @patch(f'{TARGET_MODULE}.unroll_selement')
    @patch(f'{TARGET_MODULE}.initialize_subtree')
    def test_mutate_fails_when_no_target_and_no_zeal(
        self, mock_init: MagicMock, mock_unroll: MagicMock, mock_provide: MagicMock, mock_get_structure: MagicMock
    ) -> None:
        cls = _global_reference(creative_zeal=0)
        mock_self = MagicMock()
        mock_self.is_fastened = True
        mock_self.value = None

        G = nx.DiGraph()
        G.add_node(NODE_ZERO, _typepath=[])
        mock_self._node_reference.graph = G

        mock_new_node = MagicMock()
        mock_new_node.node = 99
        mock_unroll.return_value = mock_new_node

        mock_self.get_potential_targets.return_value = []

        with pytest.raises(ByronOperatorFailure):
            cls.mutate(mock_self)
