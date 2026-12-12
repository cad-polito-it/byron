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
# v1 / January 2024 / Squillero (GX)

import byron as byron


class TestIdentifiable:
    def test_identity(self):
        class MyIdentifiable(byron.classes.IdentifiableABC):
            def __init__(self, id):
                self.id = id

            @property
            def _identity(self):
                return self.id

        obj1 = MyIdentifiable(1)
        obj2 = MyIdentifiable(2)
        obj3 = MyIdentifiable(1)

        assert obj1._identity == 1
        assert obj2._identity == 2
        assert obj3._identity == 1

    def test_hash(self):
        class MyIdentifiable(byron.classes.IdentifiableABC):
            def __init__(self, id):
                self.id = id

            @property
            def _identity(self):
                return self.id

        obj1 = MyIdentifiable(1)
        obj2 = MyIdentifiable(2)
        obj3 = MyIdentifiable(1)

        assert hash(obj1) != hash(obj2)
        assert hash(obj1) == hash(obj3)

    def test_eq(self):
        class MyIdentifiable(byron.classes.IdentifiableABC):
            def __init__(self, id):
                self.id = id

            @property
            def _identity(self):
                return self.id

        obj1 = MyIdentifiable(1)
        obj2 = MyIdentifiable(2)
        obj3 = MyIdentifiable(1)
        obj4 = None
        obj5 = "not an IdentifiableABC object"

        assert obj1 == obj3
        assert obj1 != obj2
        assert obj1 != obj4
        assert obj1 != obj5
