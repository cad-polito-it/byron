# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

# v1.1 / December 2026 / Claude Code (CC)

import uuid
from unittest.mock import MagicMock, patch

import pytest

import byron as byron
import byron.framework.shared as shared
from byron.classes.individual import Individual
from byron.classes.parameter import ParameterSharedABC
from byron.operators.initializers import generate_individual
from byron.operators.mutations import add_macro_to_bunch, remove_macro_from_bunch
from byron.tools.graph import remove_nodes


def create_dummy_parameter_class() -> type:

    class DummyParameter:
        def __init__(self) -> None:
            self.key = str(uuid.uuid4())
            self._value = 10
            self.mutate_call_count = 0

        @property
        def value(self) -> object:
            return self._value

        @value.setter
        def value(self, new_val: object) -> None:
            self._value = new_val

        def mutate(self, strength: float = 1.0) -> None:
            self.mutate_call_count += 1

        def is_correct(self, obj: object) -> bool:
            return obj == "correct_value"

    return DummyParameter


# ==========================================
# tests
# ==========================================
class TestSharedParameter:
    def test_ownership_initialization(self) -> None:
        DummyClass = create_dummy_parameter_class()
        SharedParamClass = shared.make_shared_parameter(DummyClass)

        instance1 = SharedParamClass()
        assert instance1.is_owner is True

        instance2 = SharedParamClass()
        assert instance2.is_owner is False

    def test_value_getter_and_shared_state(self) -> None:
        DummyClass = create_dummy_parameter_class()
        SharedParamClass = shared.make_shared_parameter(DummyClass)

        owner = SharedParamClass()
        viewer = SharedParamClass()

        assert owner.value == 10
        assert viewer.value == 10

    def test_value_setter_permissions(self) -> None:
        DummyClass = create_dummy_parameter_class()
        SharedParamClass = shared.make_shared_parameter(DummyClass)

        owner = SharedParamClass()
        viewer = SharedParamClass()

        owner.value = 50
        assert owner.value == 50
        assert viewer.value == 50

        viewer.value = 99

        assert viewer.value == 50
        assert owner.value == 50

    def test_mutate_permissions(self) -> None:
        DummyClass = create_dummy_parameter_class()
        SharedParamClass = shared.make_shared_parameter(DummyClass)

        owner = SharedParamClass()
        viewer = SharedParamClass()

        # 1.
        owner.mutate(strength=0.5)
        assert viewer.value == 10

        # 2.
        viewer.mutate(strength=1.0)

    def test_is_correct(self) -> None:
        DummyClass = create_dummy_parameter_class()
        SharedParamClass = shared.make_shared_parameter(DummyClass)

        p = SharedParamClass()

        assert p.is_correct("correct_value") is True
        assert p.is_correct("wrong_value") is False

    @patch('byron.classes.parameter.ParameterSharedABC._patch_info')
    def test_class_naming(self, mock_patch_info: MagicMock) -> None:
        DummyClass = create_dummy_parameter_class()

        _SharedParamClass = shared.make_shared_parameter(DummyClass)

        mock_patch_info.assert_called_once_with(name="Shared❬DummyParameter❭")


# ==========================================
# ownership after a removal (M21)
# ==========================================
@pytest.fixture
def shared_bunch() -> type:
    """A bunch of macros that share one integer."""
    value = byron.f.make_shared_parameter(byron.f.integer_parameter(0, 1_000_000))
    macros = [byron.f.macro('a {x}', x=value), byron.f.macro('b {x}', x=value)]
    return byron.f.sequence([byron.f.bunch(macros, size=(3, 6))])


def _shared(individual: Individual) -> list:
    G = individual.genome
    return [(n, p) for n in G for p in G.nodes[n].values() if isinstance(p, ParameterSharedABC)]


def test_removing_the_owner_passes_the_ownership_on(shared_bunch: type) -> None:
    byron.rrandom.seed(42)
    individual = generate_individual(top_frame=shared_bunch)
    ((node, owner),) = [(n, p) for n, p in _shared(individual) if p.is_owner]
    remove_nodes(individual.genome, [node])
    owners = [p for _, p in _shared(individual) if p.is_owner]
    assert len(owners) == 1 and owners[0] is not owner
    old = owners[0].value
    for _ in range(20):
        owners[0].mutate()
        if owners[0].value != old:
            break
    assert {p.value for _, p in _shared(individual)} == {owners[0].value} != {old}


def test_removing_another_instance_keeps_the_owner(shared_bunch: type) -> None:
    byron.rrandom.seed(42)
    individual = generate_individual(top_frame=shared_bunch)
    ((_, owner),) = [(n, p) for n, p in _shared(individual) if p.is_owner]
    node = next(n for n, p in _shared(individual) if not p.is_owner)
    remove_nodes(individual.genome, [node])
    assert [p for _, p in _shared(individual) if p.is_owner] == [owner]


def test_removing_every_instance_leaves_no_owner(shared_bunch: type) -> None:
    byron.rrandom.seed(42)
    individual = generate_individual(top_frame=shared_bunch)
    G = individual.genome
    instances = _shared(individual)
    remove_nodes(G, [n for n, _ in instances])
    newcomer = type(instances[0][1])()
    newcomer.bind(G)
    assert newcomer.is_owner


def test_remove_macro_from_bunch_keeps_an_owner(shared_bunch: type) -> None:
    byron.rrandom.seed(42)
    parents = [generate_individual(top_frame=shared_bunch) for _ in range(10)]
    for parent in parents:
        for _ in range(5):
            offspring = remove_macro_from_bunch(parent)
            if offspring:
                assert sum(p.is_owner for _, p in _shared(offspring[0])) == 1


def test_a_shared_value_survives_its_last_instance() -> None:
    """A new macro may take over the value of the last one that was removed."""
    shared = byron.f.macro('s {v}', v=byron.f.make_shared_parameter(byron.f.integer_parameter(0, 1000)))
    top_frame = byron.f.sequence([byron.f.bunch([shared, byron.f.macro('n')], size=(1, 4))])
    byron.rrandom.seed(1)
    individual = generate_individual(top_frame=top_frame)
    for _ in range(50):
        for operator in (add_macro_to_bunch, remove_macro_from_bunch):
            for child in operator(individual):
                assert child.valid
                individual = child
