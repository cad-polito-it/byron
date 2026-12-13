#!/usr/bin/env bash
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

# Compiles and runs each genome given as argument, killing it if it does not
# terminate swiftly, and prints its fitness (-1 if it fails). It is meant for
# ScriptEvaluator, as an alternative to the ParallelScriptEvaluator used in
# onemax-go.py. GNU timeout is 'gtimeout' on macOS with Homebrew coreutils;
# set TIMEOUT_CMD to override the choice
TIMEOUT_CMD=${TIMEOUT_CMD:-$(command -v gtimeout || command -v timeout)}
ALLOWED_TIME=3

if [ -z "$TIMEOUT_CMD" ]; then
    echo "evaluate-all.sh: no 'timeout' command found: expected 'gtimeout' or 'timeout' — set TIMEOUT_CMD" >&2
    exit 1
fi

for file in "$@"; do
    cp "$file" saved-"$file"
    $TIMEOUT_CMD $ALLOWED_TIME go run  main.go "$file" || ( cp "$file" "problem-$file"; echo -1 )
done

exit 0
