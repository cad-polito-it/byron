#!/usr/bin/env bash
# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

# Compiles and runs each genome given as argument, killing it if it does not
# terminate swiftly, and prints its fitness (-1 if it fails). It is meant for
# PopulationScriptEvaluator, as an alternative to the ParallelScriptEvaluator
# used in onemax-go.py. GNU timeout is 'gtimeout' on macOS with Homebrew
# coreutils; set TIMEOUT_CMD to override the choice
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
