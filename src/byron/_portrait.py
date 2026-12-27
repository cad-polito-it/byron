###################################|###|####################################
#   _____                          |   |                                   #
#  |  __ \--.--.----.-----.-----.  |===|  This file is part of Byron, an   #
#  |  __ <  |  |   _|  _  |     |  |___|  evolutionary source-code fuzzer. #
#  |____/ ___  |__| |_____|__|__|   ).(   Version 0.8a2 "Don Juan"         #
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
# v1 / December 2026 / Claude Code (CC)

"""A portrait of Lord Byron, shown by `byron.welcome()` in a notebook.

The image is a 256×256 pixel-art PNG, embedded as base64 text so that it
needs no data file in the package (the source is `extras/byron-pixel.png`).
"""

__all__ = ['PORTRAIT_PNG_BASE64']

PORTRAIT_PNG_BASE64 = (
    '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'
)
