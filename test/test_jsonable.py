# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""Tests for `Jsonable`: `to_json`, `from_json`, `save_json`, `load_json`."""

import ast
import json
from pathlib import Path
from pprint import pformat
from typing import Any

import pytest

import byron
from byron.classes.individual import Age, Individual
from byron.classes.jsonable import Jsonable, SerializationError
from byron.operators.initializers import generate_individual
from byron.randy.main import Randy
from byron.registry import Statistics


def json_round_trip(data: object) -> object:
    """What survives a JSON file."""
    return json.loads(json.dumps(data))


def test_jsonable_must_define_both_methods(tmp_path: Path) -> None:
    class Empty(Jsonable):
        pass

    with pytest.raises(NotImplementedError, match='to_json'):
        Empty().save_json(tmp_path / 'empty.json')
    with pytest.raises(NotImplementedError, match='from_json'):
        Empty().from_json({})


def test_not_implemented_is_propagated(tmp_path: Path) -> None:
    """A member that can't be marshaled stops its holder, with the context."""

    class Member(Jsonable):
        pass

    class Holder(Jsonable):
        def __init__(self) -> None:
            self.member = Member()

        def to_json(self) -> dict:
            return {'member': self.member.to_json()}

        def from_json(self, data: dict) -> None:
            self.member.from_json(data['member'])

    path = tmp_path / 'holder.json'
    with pytest.raises(
        NotImplementedError, match="Can't save .*Holder to .*holder.json: .*Member does not define 'to_json'"
    ):
        Holder().save_json(path)
    assert not path.exists()
    Jsonable.save_status(path, {'member': {}})
    with pytest.raises(NotImplementedError, match="Can't load .*Holder from .*holder.json: .*Member does not define"):
        Holder().load_json(path)


@pytest.mark.parametrize('name', ['data.json', 'data.json.gz'])
def test_save_status_and_load_status(name: str, tmp_path: Path) -> None:
    data = {'a': [1, 2.5, None, True], 'text': 'àè ✓'}
    Jsonable.save_status(tmp_path / 'sub' / name, data)
    assert Jsonable.load_status(tmp_path / 'sub' / name) == data
    assert [f.name for f in (tmp_path / 'sub').iterdir()] == [name]


@pytest.mark.parametrize(
    'parameter',
    [
        byron.g.integer_parameter(0, 2**64),
        byron.g.float_parameter(-1, 1),
        byron.g.choice_parameter([(1, 'a'), (2, 'b'), (3, 'c')]),  # not JSON values
        byron.g.array_parameter('01', 8),
        byron.g.array_parameter(range(0, 9), 4),
        byron.g.float_array_parameter(-1, 1, 4),
        byron.g.counter_parameter(),
    ],
    ids=lambda p: p.__name__,
)
def test_parameter_round_trip(parameter: type) -> None:
    byron.rrandom.seed(42)
    original = parameter()
    original.mutate(1.0)
    original.mutate(0.5)  # a float changes its sigma
    copy = parameter()
    copy.from_json(json_round_trip(original.to_json()))
    assert copy.value == original.value
    assert getattr(copy, '_raw_value', None) == getattr(original, '_raw_value', None)
    assert getattr(copy, '_sigma', None) == getattr(original, '_sigma', None)


@pytest.mark.paranoia
def test_invalid_parameter_data() -> None:
    parameter = byron.g.integer_parameter(0, 8)()
    with pytest.raises(SerializationError):
        parameter.from_json({'value': 99})
    with pytest.raises(SerializationError):
        byron.g.choice_parameter(['x', 'y'])().from_json({'index': 5})


def test_value_that_is_not_json() -> None:
    parameter = byron.g.choice_parameter([(1, 'a'), (2, 'b')])()
    parameter.mutate(1.0)
    # the base class would save the value itself, which JSON can't hold
    with pytest.raises(SerializationError, match="define 'to_json'"):
        byron.classes.parameter.ParameterABC.to_json(parameter)


def test_small_classes_round_trip() -> None:
    age = Age(3, 7)
    copy = Age()
    copy.from_json(json_round_trip(age.to_json()))
    assert copy == age
    stats = Statistics(calls=5, aborts=1, offspring=4, failures=2, successes=1)
    copy = Statistics()
    copy.from_json(json_round_trip(stats.to_json()))
    assert copy == stats


def test_randy_round_trip() -> None:
    original = Randy(42)
    original.random_float()
    copy = Randy(0)
    copy.from_json(json_round_trip(original.to_json()))
    assert [copy.random_float() for _ in range(5)] == [original.random_float() for _ in range(5)]
    with pytest.raises(SerializationError):
        copy.from_json({'generator': 'nonsense', 'calls': 0})


def test_save_json_and_load_json_are_inherited(tmp_path: Path) -> None:
    """Even a small class can be saved and loaded on its own."""
    original = Randy(42)
    original.save_json(tmp_path / 'randy.json.gz')
    copy = Randy(0)
    copy.load_json(tmp_path / 'randy.json.gz')
    assert copy.random_float() == original.random_float()


@pytest.mark.paranoia
def test_individual_round_trip() -> None:
    jmp = byron.g.macro('jmp {t}', t=byron.g.local_reference(backward=True, loop=False, forward=True))
    add = byron.g.macro('add {r}', r=byron.g.integer_parameter(0, 8))
    top_frame = byron.g.sequence([byron.g.bunch([add, jmp], size=(4, 8))])
    byron.rrandom.seed(42)
    original = generate_individual(top_frame=top_frame)
    copy = Individual(top_frame)
    copy.from_json(json_round_trip(original.to_json()))
    assert copy.create_phenotype().split('\n', 1)[1] == original.create_phenotype().split('\n', 1)[1]
    assert list(copy.genome.edges(keys=False)) == list(original.genome.edges(keys=False))
    assert copy.id == original.id and copy.valid
    with pytest.raises(AssertionError, match='non-empty genome'):
        copy.from_json(original.to_json())


def test_default_filename(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    original = Randy(42)
    original.save_json()
    assert (tmp_path / Jsonable.DEFAULT_FILENAME).exists()
    assert Jsonable.DEFAULT_FILENAME == 'byron-status.json'
    copy = Randy(0)
    copy.load_json()
    assert copy.random_float() == original.random_float()


class LiteralRandy(Randy):
    """A `Randy` saved as a Python literal instead of JSON."""

    __slots__ = ()
    DEFAULT_FILENAME = 'byron-status.txt'

    @classmethod
    def save_status(cls, filepath: str | Path, data: Any) -> None:
        Path(filepath).write_text(pformat(data), encoding='utf-8')

    @classmethod
    def load_status(cls, filepath: str | Path) -> Any:
        return ast.literal_eval(Path(filepath).read_text(encoding='utf-8'))


def test_another_format(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Overriding `save_status` and `load_status` changes only the format."""
    monkeypatch.chdir(tmp_path)
    original = LiteralRandy(42)
    original.save_json()
    assert ast.literal_eval((tmp_path / 'byron-status.txt').read_text(encoding='utf-8')) == original.to_json()
    copy = LiteralRandy(0)
    copy.load_json()
    assert copy.random_float() == original.random_float()
