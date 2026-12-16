#!/usr/bin/env python3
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

# logging.basicConfig(
#     format="[%(asctime)s] %(levelname)s:%(message)s",
#     datefmt="%H:%M:%S",
#     level=logging.INFO,
# )
import byron

r = byron.lib.choice_parameter_instance(["ax", "bx", "cx", "dx"])
v = byron.lib.integer_parameter_instance(0, 256)
t = "mov {reg}, 0x{val:x} // {val}"

m = byron.lib.Macro()
m.text = t
m["reg"] = r
m["val"] = v
logging.info("macro: %s", m)

m2 = byron.lib.Macro("Register:{a} Id1:{_id} Id2:{_id} Unset:{u}", a=r)
logging.info("macro: %s", m2)
