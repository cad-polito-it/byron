# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

import byron as byron


class TestIdentifiable:
    def test_identity(self) -> None:
        class MyIdentifiable(byron.classes.IdentifiableABC):
            def __init__(self, id: int) -> None:
                self.id = id

            @property
            def _identity(self) -> int:
                return self.id

        obj1 = MyIdentifiable(1)
        obj2 = MyIdentifiable(2)
        obj3 = MyIdentifiable(1)

        assert obj1._identity == 1
        assert obj2._identity == 2
        assert obj3._identity == 1

    def test_hash(self) -> None:
        class MyIdentifiable(byron.classes.IdentifiableABC):
            def __init__(self, id: int) -> None:
                self.id = id

            @property
            def _identity(self) -> int:
                return self.id

        obj1 = MyIdentifiable(1)
        obj2 = MyIdentifiable(2)
        obj3 = MyIdentifiable(1)

        assert hash(obj1) != hash(obj2)
        assert hash(obj1) == hash(obj3)

    def test_eq(self) -> None:
        class MyIdentifiable(byron.classes.IdentifiableABC):
            def __init__(self, id: int) -> None:
                self.id = id

            @property
            def _identity(self) -> int:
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
