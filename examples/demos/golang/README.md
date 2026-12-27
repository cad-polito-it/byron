> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Onemax in Go

Byron evolves Go programs. Each individual defines `evolved_function() uint64`; `main.go` calls it and prints the number of 1 bits in the result, which is the fitness to maximize (at most 64).

## Requirements

- The [Go](https://go.dev/dl/) toolchain, with `go` in the `PATH`.
- Optionally, matplotlib, to draw each final individual as a graph.
- Optionally, for `evaluate-all.sh`, GNU `timeout` (`gtimeout` on macOS with Homebrew `coreutils`).

## Files

| File | Content |
|---|---|
| `golang.py` | The grammar (`grammar()`): a Go program with package-level variables, `evolved_function`, and the helper functions it calls. |
| `main.go` | The fixed part of every program: `main`, which prints the fitness, and `div`, a division that returns 0 instead of panicking when the divisor is 0. `main` limits the stack to 1 MiB, so that an endless recursion fails at once instead of taking seconds and 1 GB of memory, and stops `evolved_function` when it runs for more than 1 second (`timed out after 1s`). |
| `onemax-go.py` | The evolution, with `simple_ea` and a `ParallelScriptEvaluator` that runs `go run onemax.go main.go` for each individual. |
| `onemax-go.ipynb` | The same, step by step: the grammar, a random individual and a short evolution. |
| `evaluate-all.sh` | An alternative evaluator for `PopulationScriptEvaluator`: it compiles and runs the files given as arguments, with a time limit. |
| `Makefile` | `make run`, `make fmt` and `make clean`. |

## Running

```shell
uv run python onemax-go.py                      # or: make run
uv run python onemax-go.py -g 20 --mu 20 -s 7   # 20 generations, 20 individuals, seed 7
uv run python onemax-go.py --resume              # resume from the latest results/checkpoint_*.json
uv run python onemax-go.py --help
```

The script works in its own folder, whatever the current directory. It stops after `--generations` generations (100 by default) or when an individual reaches 64, and saves the final population in `--output` (`results/` by default): the Go source of each individual and, with matplotlib, two drawings of its genome. At each generation, it also saves a checkpoint there, `checkpoint_{generation}.json` (e.g. `checkpoint_7.json`), and deletes the one of the previous generation; if a checkpoint already exists, the run stops at once: use `--resume` to continue that run (or `--resume FILE` for another checkpoint), or remove the file to start over. A program that does not compile, panics, overflows its stack or runs for more than 1 second gets a fitness of -1.

## The grammar

A random individual looks like this:

```go
// Automagically written by Byron v0.8a1 on 16-Dec-2026 at 07:19:08
package main
var n1867 uint64
var n1868 uint64
func evolved_function() uint64 {
	n1868 = n1868 + n1868
	n1867 = n1876(n1867)
	n1868 = div(n1867, n1867)
	return n1867
}
func n1876(foo uint64) uint64 {
	foo = n1886(foo)
	foo &= 78
	foo += 48
	foo *= 80
	foo ^= 157
	foo *= 186
	return foo
}
func n1886(foo uint64) uint64 {
	foo |= 97
	foo &= 95
	foo |= 26
	return foo
}
```

- The variables are declared at package level, where Go accepts unused variables; it rejects unused local ones. A reference to a variable can create a new one, which is printed after the first two (`force_parent`).
- The body of `evolved_function` is a bunch of 2 to 19 operations: a variable updated with a constant (`+ * / & ^ |`), a variable set to an operation between two variables (`+ * & ^ |`, or `div`), or a call to a helper function.
- A helper function updates its argument `foo` with 2 to 9 operations: an update with a constant (`+ * / & ^ |`), or a call to a helper function, one operation in seven on average.
- A call, in `evolved_function` or in a helper function, can create a new helper function, which is appended at the end of the program. A helper function can call itself, or a helper function that calls it back: such a recursion never ends, and the program fails with a stack overflow. About one random program in three does.
- Constants are between 1 and 255, and there is no subtraction: a single `|= 2**64 - 1` or `0 - 1` would reach 64 at once. Filling all 64 bits takes the combination of several operations.
