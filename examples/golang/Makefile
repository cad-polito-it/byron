# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

SHELL=/bin/sh

help:
	# Use 'make run', 'make fmt' or 'make clean'

run:
	uv run python onemax-go.py

fmt:
	go fmt *.go

clean:
	-rm -f individual[0-9]*.go saved-individual[0-9]*.go problem-individual[0-9]*.go
	-rm -f *-ind*[a-f0-9]*.go
	-rm -f *.png
	-rm -rf results

.PHONY: help run fmt clean
