# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

import byron as byron


class MyFrame(byron.classes.FrameABC):
    def __init__(self, parameters=None):
        super().__init__(parameters=parameters)

    @property
    def successors(self):
        return []

    @property
    def name(self):
        return "MyFrame"

    def dump(self, extra_parameters):
        return f"{self.name}({self.parameters})"

    def is_valid(self, obj):
        return True

    def mutate(self, mutation_rate: float) -> type[byron.classes.EvolvableABC]:
        pass


class MyMacro(byron.classes.Macro):
    def __init__(self, parameters=None):
        super().__init__(parameters=parameters)

    @property
    def successors(self):
        return []

    @property
    def name(self):
        return "MyMacro"

    def dump(self, extra_parameters):
        return f"{self.name}({self.parameters})"

    def is_valid(self, obj):
        return True

    def mutate(self, mutation_rate: float) -> type[byron.classes.EvolvableABC]:
        pass


def test_cook_sequence():
    expected_output = [byron.classes.FrameABC, MyFrame, byron.classes.Macro, MyMacro]
    cooked = byron.g.utilities.cook_selement_list([byron.classes.FrameABC, MyFrame, byron.classes.Macro, MyMacro])
    assert cooked == expected_output

    # somelist = [FrameABC, FrameABC]
    # cooked = cook_sequence(somelist)
    # print("smth is cooked")
    # print(cooked)
