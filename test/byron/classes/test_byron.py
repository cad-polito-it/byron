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

import networkx as nx

from byron.classes.byron import Byron

# def test_str_method():
#     byron = Byron()
#     expected_str = (
#         f'This is Byron v{Byron.__version__} "{Byron.__codename__}"'
#     )
#     assert str(byron) == expected_str, (
#         "The __str__ method does not return the expected string."
#     )

# def test_version():
#     byron = Byron()
#     expected_version = f'{Byron.__version__} "{Byron.__codename__}"'
#     assert byron.version == expected_version, (
#         "Version attribute does not match."
#     )


def test_networkx_version():
    byron = Byron()

    expected_nx_version = f'{nx.__version__}'
    assert byron.nx == expected_nx_version, "NetworkX version attribute does not match."


def test_python_version():
    byron = Byron()
    import sys

    expected_python_version = f'{sys.version}'
    assert byron.python == expected_python_version, "Python version attribute does not match."


def test_system_version():
    byron = Byron()
    import platform

    expected_system_version = f'{platform.version()}'
    assert byron.system == expected_system_version, "System version attribute does not match."


def test_machine_info():
    byron = Byron()
    import platform

    import psutil

    desc = f'{platform.machine()} ({platform.processor()})'
    if psutil:
        desc += (
            f'; {psutil.cpu_count(logical=False)} physical cores'
            + f' ({psutil.cpu_count(logical=True)} logical)'
            + f'; {psutil.virtual_memory().total // 2**20:,} MiB RAM'
        )
    assert byron.machine == desc, "Machine information does not match."


# def test_getattr_invalid():
#     byron = Byron()
#     # Use a try-except block to assert a SyntaxError is raised
#     try:
#         _ = byron.invalid_attr
#         assert False, "SyntaxError was not raised for an invalid attribute"
#     except SyntaxError:
#         pass  # This is the expected outcome
