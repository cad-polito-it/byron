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

import logging
from copy import deepcopy

try:
    import byron
except ModuleNotFoundError:
    import os
    import sys

    sys.path.append(os.curdir)
    sys.path.append(os.pardir)
    import byron

# byron.set_logger_level(logging.INFO)

byron.logger.setLevel(logging.DEBUG)
byron.rrandom.seed(42)

register = byron.f.choice_parameter(["ah", "bh", "ch", "dh", "al", "bl", "cl", "dl"])
byte = byron.f.integer_parameter(0, 2**8)
# test_10 = byron.f.integer_parameter(1, 10)
# test_byte = byron.f.integer_parameter(0, 255)
# test_byte = byron.f.integer_parameter(2, 65536 + 1)
# test_byte = byron.f.integer_parameter(1, 2**32)
# test_bool = byron.f.integer_parameter(1, 2)
# register = register()
# byte = byte()
add = byron.f.macro("add {r}, 0x{v:02x} {_comment} ie. {_node} adds {v} to register {r}", r=register, v=byte)
sub = byron.f.macro("sub {r}, 0x{v:02x} {_comment} ie. {_node} subtracts {v} from register {r}", r=register, v=byte)
code_up = byron.f.bunch([add, sub], size=(1, 4))
code_down = byron.f.bunch([add, sub], size=(1, 4))

zap = byron.f.sequence([(code_up, 2), (code_down, 3)])
pass

# REFERENCES
local_ref = byron.f.local_reference(backward=True, loop=False, forward=True)
jmp = byron.f.macro("branch {target}", target=local_ref)
test_jmp = byron.f.bunch(jmp, size=(2, 4))

global_ref = byron.f.global_reference("Program")
call = byron.f.macro("jmp {target}", target=global_ref)
test_call = byron.f.bunch(call, size=5)
mycode = byron.f.sequence([code_up, test_call, code_down], name="MyCode")

prologue = byron.f.bunch(byron.f.macro("{_comment} PROLOGUE (node {_node.path_string})"))
epilogue = byron.f.bunch([byron.f.macro("{_comment} EPILOGUE (node {_node.path_string})")])

program = byron.f.sequence([prologue, test_call, mycode, test_call, epilogue], name="Program")
# program = byron.f.sequence([prologue, test_jmp, test_call, test_jmp, epilogue])

# program.add_check(lambda node: node.successors[1].out_degree == node.successors[2].out_degree)
# code_up.add_check(
#    lambda node: all(node.successors[i].macro.v < node.successors[i + 1].macro.v for i in range(node.out_degree - 1)))
# code_down.add_check(
#    lambda node: all(node.successors[i].macro.v > node.successors[i + 1].macro.v for i in range(node.out_degree - 1)))

population = byron.classes.population.Population(top_frame=program)
population += byron.operators.random_individual(program)
# population.individuals.clear()
# opulation.add_random_individual()

population.individuals.append(deepcopy(population.individuals[0]))
I0 = population.individuals[0]
I1 = population.individuals[1]

I0.as_forest(filename="structure-tree", figsize=(25, 15), bbox_inches="tight")
I0.as_lgp(filename="code.png", figsize=(25, 15), bbox_inches="tight")

byron.rrandom.seed()
print(I0 == I1)
I1.G.dfs_nodes[19]["_macro"].population_extra_parameters["target"].safe_mutate(1)
print(I0 == I1)

with open("p0.s", "w") as F:
    F.write(population.dump_individual(0, {"$dump_node_info": True}))
with open("p1.s", "w") as F:
    F.write(population.dump_individual(1, {"$dump_node_info": True}))

pass
