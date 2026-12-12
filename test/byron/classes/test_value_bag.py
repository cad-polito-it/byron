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
# v1 / August 2023 / Squillero (GX)

import pytest

from byron.classes.value_bag import ValueBag


def test_valuebag_init():
    vb = ValueBag()
    assert isinstance(vb, ValueBag)


def test_valuebag_read_only():
    vb = ValueBag()
    with pytest.raises(NotImplementedError):
        vb['key'] = 'value'

    with pytest.raises(NotImplementedError):
        del vb['key']


def test_valuebag_missing():
    vb = ValueBag()
    assert vb.__missing__("$flag") is False
    assert vb.__missing__("normal_key") is None


def test_valuebag_safe_keys():
    vb = ValueBag({"safe_key": "value", "_private": "hidden"})
    assert "safe_key" in vb.keys()
    assert "_private" in vb.keys()


def test_valuebag_attr_access():
    vb = ValueBag({"safe_key": "value"})
    assert vb.safe_key == "value"


def test_valuebag_or_ior():
    vb1 = ValueBag({"key1": "value1"})
    vb2 = ValueBag({"key2": "value2"})
    vb3 = vb1 | vb2
    assert "key1" in vb3 and "key2" in vb3
    vb1 |= vb2
    assert "key2" in vb1


def test_valuebag_getattr_invalid():
    vb = ValueBag()
    assert vb.invalid_key is None


def test_valuebag_flag_keys():
    vb = ValueBag()
    assert vb["$missing_flag"] is False


def test_valuebag_update_or():
    vb1 = ValueBag({"key1": "value1"})
    vb2 = {"key2": "value2"}
    vb1 |= vb2
    assert "key2" in vb1


# todo add __hash__(self) in the value_bag
def test_valuebag_hashable():
    vb = ValueBag({"key": "value"})
    assert isinstance(hash(vb), int), "ValueBag should be hashable"


def test_valuebag_repr():
    vb = ValueBag({"key": "value"})
    assert isinstance(repr(vb), str)


def test_valuebag_iter():
    vb = ValueBag({"key1": "value1", "key2": "value2"})
    keys = [k for k in vb]
    assert "key1" in keys and "key2" in keys
