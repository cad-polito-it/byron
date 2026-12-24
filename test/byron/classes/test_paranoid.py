# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

import byron as byron


class MyParanoid(byron.classes.Paranoid):
    pass


class TestParanoid:
    def test_run_paranoia_checks(self) -> None:
        paranoid = MyParanoid()
        assert paranoid.run_paranoia_checks() == True
