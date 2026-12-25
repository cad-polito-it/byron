#!/usr/bin/env python3
# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

import byron

generators = [op for op in byron.sys.get_operators() if op.num_parents is None]


def get_base_macros():
    macros = list()
    macros.append(byron.g.macro('int 0x{num:X}', num=byron.g.integer_parameter(0, 2**32)))
    macros.append(byron.g.macro('float 0x{num:X}', num=byron.g.float_parameter(-1, 1)))
    macros.append(byron.g.macro('array 0x{num:X}', num=byron.g.array_parameter('01-', 64)))
    macros.append(byron.g.macro('choice 0x{num:X}', num=byron.g.choice_parameter('ABCDEFG')))
    return macros


bar1 = byron.g.macro('bar {ref}', ref=byron.g.global_reference('bunch1'))
bar2 = byron.g.macro('bar {ref}', ref=byron.g.global_reference('bunch2', first_macro=True))
bunch1 = byron.g.bunch(get_base_macros() + [bar2], size=size // 2, name='bunch1')
bunch2 = byron.g.bunch(get_base_macros() + [bar1], size=size // 2, name='bunch2')
body = byron.g.sequence([bunch1, bunch2])
individuals[size].extend(generator(body))
individuals[size].extend(generator(body))
