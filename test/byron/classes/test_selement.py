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

import pytest

from byron.classes.selement import SElement


class TestSElement:
    def test_instantiation(self):
        element = SElement()
        assert isinstance(element, SElement)

    def test_equality(self):
        element1 = SElement()
        element2 = SElement()
        assert element1 != element2
        assert element1 == element1

    def test_representation(self):
        element = SElement()
        expected_repr = f"<SElement at {hex(id(element))}>"
        assert repr(element) == expected_repr

    def test_hash(self):
        element = SElement()
        assert hash(element) == id(element)

    def test_add_node_check(self):
        def dummy_check(node):
            return True

        SElement.add_node_check(dummy_check)
        assert dummy_check in SElement.NODE_CHECKS

    def test_is_valid(self):
        def always_true_check(node):
            return True

        SElement.add_node_check(always_true_check)
        element = SElement()
        assert element.is_valid(None) is True


@pytest.fixture
def cleanup_node_checks():
    yield
    SElement.NODE_CHECKS = []


@pytest.mark.usefixtures("cleanup_node_checks")
class TestSElementWithCleanup(TestSElement):
    pass
