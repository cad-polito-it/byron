//##################################|###|####################################
//   _____                          |   |                                   #
//  |  __ \--.--.----.-----.-----.  |===|  This file is part of Byron, an   #
//  |  __ <  |  |   _|  _  |     |  |___|  evolutionary source-code fuzzer. #
//  |____/ ___  |__| |_____|__|__|   ).(   Version 0.8a1 "Don Juan"         #
//        |_____|                    \|/                                    #
//################################### ' #####################################

// Copyright 2023-26 Giovanni Squillero and Alberto Tonda
//
// Licensed under the Apache License, Version 2.0 (the "License");
// you may not use this file except in compliance with the License.
// You may obtain a copy of the License at:
//
//     http://www.apache.org/licenses/LICENSE-2.0
//
// Unless required by applicable law or agreed to in writing, software
// distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
// WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
//
// See the License for the specific language governing permissions and
// limitations under the License.

// =[ HISTORY ]===============================================================
// v1 / August 2023 / Squillero (GX)
// v2 / December 2026 / Claude Code (CC)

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
