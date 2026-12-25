# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

import byron

byron.rrandom.seed()
var = byron.g.macro("{v}", v=byron.g.choice_parameter("abcde"))
num = byron.g.macro("{n}", n=byron.g.integer_parameter(0, 100 + 1))
terminal = byron.g.alternative([var, num])
open = byron.g.macro("(")
close = byron.g.macro(")")
operations = byron.g.macro("{op}", op=byron.g.choice_parameter("+-*/"))

bnf = byron.g.bnf(
    [[terminal], [open, byron.g.SELF, operations, byron.g.SELF, close]], extra_parameters={"_text_after_macro": ""}
)

SEED = 59
byron.rrandom.seed(SEED)
P = byron.classes.Population(top_frame=bnf, fitness_function=None)
P.add_random_individual()
print(P.dump_individual(len(P.individuals) - 1))

exit()

zap = list()
P = byron.Population(top_frame=bnf, fitness_function=None)
for x in tqdm(range(10)):
    byron.rrandom.seed(SEED)
    P.add_random_individual()
    txt = P.dump_individual(
        len(P.individuals) - 1, extra_parameters={"$dump_node_info": False, "_text_after_macro": " "}
    )
    zap.append(txt)

assert all(i == zap[0] for i in zap)

pass
