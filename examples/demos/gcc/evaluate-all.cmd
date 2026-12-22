@echo off
rem This file is part of Byron v0.8 <https://pypi.org/project/byron/>
rem Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
rem SPDX-License-Identifier: Apache-2.0

for %%x in (%*) do (
    copy "%%~x" onemax.s >NUL:
    make -s
)
