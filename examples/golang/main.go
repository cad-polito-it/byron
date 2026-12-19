// This file is part of Byron v0.8 <https://pypi.org/project/byron/>
// Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
// SPDX-License-Identifier: Apache-2.0

package main

import (
	"context"
	"fmt"
	"os"
	"runtime/debug"
	"time"
)

// div divides a by b, and returns 0 when b is 0 instead of panicking
func div(a, b uint64) uint64 {
	if b == 0 {
		return 0
	}
	return a / b
}

func main() {
	// Claude [16-dec-2026]: a recursion that never ends overflows a 1 MiB
	// stack at once, instead of taking seconds and 1 GB of memory; a program
	// that runs for more than 1 second times out
	debug.SetMaxStack(1 << 20)
	const timeout = time.Second
	ctx, cancel := context.WithTimeout(context.Background(), timeout)
	defer cancel()

	// evolved_function cannot check the context, so it runs in its own
	// goroutine, and main stops waiting for it when the time is up
	result := make(chan uint64, 1)
	go func() { result <- evolved_function() }()
	var num uint64
	select {
	case num = <-result:
	case <-ctx.Done():
		fmt.Fprintf(os.Stderr, "evolved_function timed out after %v\n", timeout)
		os.Exit(1)
	}

	var bits uint64
	for num != 0 {
		bits += num & uint64(0x1)
		num >>= 1
	}
	fmt.Println(bits)

}
