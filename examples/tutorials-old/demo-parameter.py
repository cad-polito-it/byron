#!/usr/bin/env python3
# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

import byron

# BASIC PARAMETERS

m_int = byron.g.macro(
    "{var} = {num1} {op} {num2}",
    var=byron.g.choice_parameter(["x", "y", "z"]),
    num1=byron.g.integer_parameter(0, 256),
    op=byron.g.choice_parameter(list("+-*")),
    num2=byron.g.integer_parameter(0, 256),
)
m_float = byron.g.macro(
    "{var} = {var} * {num}", var=byron.g.choice_parameter(["x", "y", "z"]), num=byron.g.float_parameter(0, 1)
)
m_array = byron.g.macro("DNA: {dna}", dna=byron.g.array_parameter("CGAT", 42))
macros = [m_int, m_float, m_array]

##block = byron.g.bunch(macros, size=10)
##population = byron.classes.Population(block)
##population += byron.operators.random_individual(population.top_frame)
##individual = population[-1]
##print(f"# {individual!r}")
##print(f"{individual}")
##print()
##print(population.dump_individual(0))
##
##exit(0)

# LOCAL REFERENCE

m_jmp = byron.g.macro("JUMP TO {ref}", ref=byron.g.local_reference())

# block = byron.g.bunch(macros, size=10)
# population = byron.classes.Population(block)
# population += byron.operators.random_individual(population.top_frame)
# individual = population[-1]
# print(f"{individual} ({individual!r})")
# print()
# print(population.dump_individual(0))

# GLOBAL REFERENCE

zap = byron.g.macro("zap!")
subs = byron.g.bunch([zap], size=3, name="whazoo")

# m_outer = byron.g.macro(
#     "OUTER JUMP TO {ref}",
#     ref=byron.g.global_reference(target_frame=subs, creative_zeal=1),
# )
m_outer = byron.g.macro(
    "OUTER JUMP TO {ref}", ref=byron.g.global_reference(target_frame="whazoo", creative_zeal=1, first_macro=False)
)
block2 = byron.g.sequence([m_int, m_outer])

population = byron.classes.Population(block2)
population += byron.operators.random_individual(population.top_frame)
individual = population[-1]
print(f"{individual} ({individual!r})")
print()
print(population.dump_individual(0))

individual.as_lgp(filename="demo_parameter-lgp.png", bbox_inches="tight")
individual.as_forest(filename="demo_parameter-forest.png", bbox_inches="tight")

pass
