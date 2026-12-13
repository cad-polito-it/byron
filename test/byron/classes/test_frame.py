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

from byron.classes.frame import FrameABC, FrameAlternative, FrameSequence, MacroBunch
from byron.classes.selement import SElement


class TestFrame(FrameABC):
    __test__ = False

    def __init__(self, parameters=None):
        super().__init__()
        self._parameters = parameters if parameters is not None else {}

    @property
    def successors(self) -> list[type[SElement]]:
        return []


# Test cases for FrameABC
def test_frame_initialization():
    frame = TestFrame()
    assert frame._checks == []


def test_frame_str_representation():
    frame = TestFrame()
    assert str(frame) == frame.__class__.__name__


def test_frame_valid_property():
    frame = TestFrame()
    assert frame.valid == True  # Assuming the default behavior


def test_frame_successors_property():
    frame = TestFrame()
    assert frame.successors == []


def test_frame_run_paranoia_checks():
    frame = TestFrame()
    assert frame.run_paranoia_checks() is True  # Assuming it returns True


def test_frame_name_class_method():
    print(TestFrame.name)
    assert TestFrame.name == "TestFrame"


def test_frame_shannon_property():
    frame = TestFrame()
    assert frame.shannon == [hash(frame.__class__)]


def test_frame_sequence_instantiation():
    assert FrameSequence() is not None


def test_frame_alternative_instantiation():
    assert FrameAlternative() is not None


def test_frame_macro_bunch_instantiation():
    assert MacroBunch() is not None


def test_frame_initialization_with_parameters():
    params = {'param1': 'value1', 'param2': 'value2'}
    frame = TestFrame(parameters=params)
    assert frame._parameters == params


def test_frame_equality():
    frame1 = TestFrame()
    frame2 = TestFrame()
    # Assuming the equality is not defined, they should not be equal
    assert frame1 != frame2


def test_frame_method_output():
    frame = TestFrame()
    assert frame.run_paranoia_checks() == True  # Default behavior


def test_frame_complex_return_type():
    frame = TestFrame()
    # Testing the type of the return value from successors
    assert isinstance(frame.successors, list)


def test_frame_class_attributes():
    # This tests the class method 'name'
    assert TestFrame.name == "TestFrame"
