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

from typing import Type

import byron as byron


class FrameConcrete(byron.classes.FrameABC):
    _name_counter = {}

    def mutate(self, strength: float = 1.0) -> None:
        pass

    @property
    def successors(self) -> list[Type['byron.classes.FrameABC'] | Type[byron.classes.Macro]]:
        return []


def test_frame_instance_creation():
    frame_instance = FrameConcrete(parameters={'test': 'test'})
    assert frame_instance._parameters == {'test': 'test'}


def test_frame_eq_method():
    frame_instance1 = FrameConcrete()
    frame_instance2 = FrameConcrete()
    assert frame_instance1 == frame_instance2


def test_frame_dump_method():
    frame_instance = FrameConcrete()
    assert frame_instance.dump(byron.classes.ValueBag()) == ''


def test_frame_is_valid():
    frame_instance = FrameConcrete()
    assert frame_instance.is_valid(None) == True
