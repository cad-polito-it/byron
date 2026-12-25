# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

import byron

# byron.rrandom.seed(42)

register = byron.g.choice_parameter(["ah", "bh", "ch", "dh", "al", "bl", "cl", "dl"])
word = byron.g.integer_parameter(0, 2**16)
int_op = byron.g.choice_parameter(["add", "sub", "and", "or", "xor"])
inst = byron.g.macro("{op} {r}, 0x{v:02x}", op=int_op, r=register, v=word)

call = byron.g.macro("call {sub}", sub=byron.g.global_reference("Wazoo", first_macro=True, creative_zeal=1))

vanilla = byron.g.bunch([inst, inst, call], size=(1, 6))
entry_point = byron.g.macro("\nproc {_node} NEAR:", _label="")
proc = byron.g.sequence([entry_point, vanilla, "ret"], name="Wazoo")

# call = byron.g.macro('call {sub}', sub=byron.g.integer_parameter(0, 256))
body = byron.g.bunch([inst, inst, inst, call], size=10)

# prologue = byron.g.bunch(byron.g.macro('{_comment} PROLOGUE (node {_node.path_string})'))
# epilogue = byron.g.bunch([byron.g.macro('{_comment} EPILOGUE (node {_node.path_string})')])

program = byron.g.sequence([body])

population = byron.classes.population.Population(top_frame=program, fitness_function=None)
population.add_random_individual()

print(population.dump_individual(0, {"$dump_node_info": True}))
I = population.individuals[0]
I.as_forest(filename="syntactic-tree.png", figsize=(25, 15), bbox_inches="tight")
I.as_lgp(filename="code.png", figsize=(25, 15), bbox_inches="tight")

pass
