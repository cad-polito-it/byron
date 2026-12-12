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

byron.rrandom.seed()
var = byron.f.macro("{v}", v=byron.f.choice_parameter("abcde"))
num = byron.f.macro("{n}", n=byron.f.integer_parameter(0, 100 + 1))
terminal = byron.f.alternative([var, num])
open = byron.f.macro("(")
close = byron.f.macro(")")
operations = byron.f.macro("{op}", op=byron.f.choice_parameter("+-*/"))

bnf = byron.f.bnf(
    [[terminal], [open, byron.f.SELF, operations, byron.f.SELF, close]], extra_parameters={"_text_after_macro": ""}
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
