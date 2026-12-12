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

import byron

byte = byron.f.integer_parameter(0, 256)
reg = byron.f.choice_parameter(["ax", "bx", "cx"])
macro1 = byron.f.macro("{reg} = {val:#x}  ; hey {reg}", reg=reg, val=byte)
macro2 = byron.f.macro("jmp {target}", target=byron.f.local_reference(backward=False, loop=False))
sub = byron.f.bunch([macro1], size=(5, 11), name="xxx")
macro3 = byron.f.macro("call {target}", target=byron.f.global_reference("xxx"))
prog = byron.f.bunch([macro1, macro2, macro3], size=20)
pop = byron.classes.Population(prog, None)
pop.add_random_individual()
pop.individuals[0]
