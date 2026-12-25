# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

import byron

byte = byron.g.integer_parameter(0, 256)
reg = byron.g.choice_parameter(["ax", "bx", "cx"])
macro1 = byron.g.macro("{reg} = {val:#x}  ; hey {reg}", reg=reg, val=byte)
macro2 = byron.g.macro("jmp {target}", target=byron.g.local_reference(backward=False, loop=False))
sub = byron.g.bunch([macro1], size=(5, 11), name="xxx")
macro3 = byron.g.macro("call {target}", target=byron.g.global_reference("xxx"))
prog = byron.g.bunch([macro1, macro2, macro3], size=20)
pop = byron.classes.Population(prog, None)
pop.add_random_individual()
pop.individuals[0]
