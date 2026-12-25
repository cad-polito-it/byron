# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

import byron


def test_shared() -> None:
    # byron.logging.set_level(byron.logging.WARNING)

    p = byron.g.integer_parameter(0, 10_000_000)
    for p in [
        byron.g.integer_parameter(0, 10_000_000),
        byron.g.float_parameter(0, 1.0),
        byron.g.choice_parameter(range(10_000)),
        byron.g.array_parameter("01X", 256),
    ]:
        s = byron.g.make_shared_parameter(p)

        i1 = s()
        i2 = s()
        assert i1.value == i2.value
        i1.mutate(1)
        assert i1.value == i2.value
        tmp = i1.value
        i2.mutate()
        assert i1.value == i2.value
        assert i1.value == tmp

        s2 = byron.g.make_shared_parameter(p)
        i3 = s2()
        i3.mutate()
        assert i1.value == i2.value
        assert i1.value != i3.value
