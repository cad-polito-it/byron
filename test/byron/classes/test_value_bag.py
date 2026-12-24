# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

import pytest

from byron.classes.value_bag import ValueBag


def test_valuebag_init() -> None:
    vb = ValueBag()
    assert isinstance(vb, ValueBag)


def test_valuebag_read_only() -> None:
    vb = ValueBag()
    with pytest.raises(NotImplementedError):
        vb['key'] = 'value'

    with pytest.raises(NotImplementedError):
        del vb['key']


def test_valuebag_missing() -> None:
    vb = ValueBag()
    assert vb.__missing__("$flag") is False
    assert vb.__missing__("normal_key") is None


def test_valuebag_safe_keys() -> None:
    vb = ValueBag({"safe_key": "value", "_private": "hidden"})
    assert "safe_key" in vb.keys()
    assert "_private" in vb.keys()


def test_valuebag_attr_access() -> None:
    vb = ValueBag({"safe_key": "value"})
    assert vb.safe_key == "value"


def test_valuebag_or_ior() -> None:
    vb1 = ValueBag({"key1": "value1"})
    vb2 = ValueBag({"key2": "value2"})
    vb3 = vb1 | vb2
    assert "key1" in vb3 and "key2" in vb3
    vb1 |= vb2
    assert "key2" in vb1


def test_valuebag_getattr_invalid() -> None:
    vb = ValueBag()
    assert vb.invalid_key is None


def test_valuebag_flag_keys() -> None:
    vb = ValueBag()
    assert vb["$missing_flag"] is False


def test_valuebag_update_or() -> None:
    vb1 = ValueBag({"key1": "value1"})
    vb2 = {"key2": "value2"}
    vb1 |= vb2
    assert "key2" in vb1


# todo add __hash__(self) in the value_bag
def test_valuebag_hashable() -> None:
    vb = ValueBag({"key": "value"})
    assert isinstance(hash(vb), int), "ValueBag should be hashable"


def test_valuebag_repr() -> None:
    vb = ValueBag({"key": "value"})
    assert isinstance(repr(vb), str)


def test_valuebag_iter() -> None:
    vb = ValueBag({"key1": "value1", "key2": "value2"})
    keys = [k for k in vb]
    assert "key1" in keys and "key2" in keys
