# Examples

This folder holds the material that shows how to use Byron, split into two subfolders:

* [demos/](demos/): complete, runnable experiments. Each one sets up a grammar, an evaluator, and an evolutionary run, and it is meant to be run as it is to see Byron at work.
* [tutorials/](tutorials/): step-by-step introductions to the framework and to the parts of the API. Read them in order, or pick the topic you need.

## Demos

* [classics/](demos/classics/): the classic toy problems (OneMax, ReverseOneMax, TwoMax, Knapsack). They are plain Python scripts, the best starting point.
* [checkpoints/](demos/checkpoints/): saving, loading and resuming a run, and running one evolution across several sessions. See [CHECKPOINTS_README.md](demos/checkpoints/CHECKPOINTS_README.md).
* [gcc/](demos/gcc/): evolves x86-64 and ARM64 assembly, evaluated by compiling and running the programs with GCC and a Makefile.
* [golang/](demos/golang/): evolves Go programs that are compiled and run by an external evaluator. See [README.md](demos/golang/README.md).
* [mips/](demos/mips/): evolves MIPS assembly, evaluated by external tools.
* [riscv/](demos/riscv/): evolves RISC-V assembly, evaluated by external tools.
* [psb2/](demos/psb2/): program synthesis problems from the PSB2 benchmark suite. See [README.md](demos/psb2/README.md).
* [shell-evaluators/](demos/shell-evaluators/): an example of evaluation through a shell script.
* [byron-paper.ipynb](demos/byron-paper.ipynb): a notebook on Byron.

Some demos come with a `Makefile` or an evaluation script; read the header of the Python file before running it.

## Tutorials

* [basic.ipynb](tutorials/basic.ipynb): a first notebook, from the import of the package to the first run.
* [constraints/](tutorials/constraints/): a five-part series on how to describe a grammar: macros and parameters, frames, local references, global references, and checks.
* [evolution/](tutorials/evolution/): the genetic operators, and a Go example.
* [examples/](tutorials/examples/): longer worked examples: assembly, BNF grammars, and variables.
* [demo-parameter.py](tutorials/demo-parameter.py), [fitness-demo.py](tutorials/fitness-demo.py), [parameters-playground.py](tutorials/parameters-playground.py): short scripts that you can edit and run to try parameters and fitness functions.

## Running

From the root of the repository, with the dependencies installed (`uv sync --all-extras`):

```shell
uv run python examples/demos/classics/onemax.py
```

## Conventions

* Examples use Byron's random generator, `byron.rrandom`, never `random` or NumPy's generators, so that runs are reproducible.
