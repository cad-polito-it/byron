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

import byron as byron


def test_make_shared_parameter():
    for p in [
        byron.f.integer_parameter(0, 10_000_000),
        byron.f.float_parameter(0, 1.0),
        byron.f.choice_parameter(range(10_000)),
        byron.f.array_parameter("01X", 256),
    ]:
        SharedParameter = byron.f.make_shared_parameter(p)
        shared_param1 = SharedParameter()
        shared_param2 = SharedParameter()

        assert shared_param1.value == shared_param2.value

        tmp = shared_param1.value
        shared_param1.mutate(1)
        assert shared_param1.value == shared_param2.value
        assert shared_param1.value != tmp

        SharedParameter2 = byron.f.make_shared_parameter(p)
        shared_param3 = SharedParameter2()

        tmp2 = shared_param3.value
        shared_param3.mutate()
        assert shared_param3.value != tmp2

        assert shared_param1.value != shared_param3.value
        assert shared_param2.value != shared_param3.value
