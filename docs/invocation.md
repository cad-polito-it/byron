# Invocation

Byron is a Python library: An evolutionary run is a Python script (or a notebook) that describes the grammar, the evaluator, and the evolutionary algorithm. The command `byron` only inspects the checkpoints that a run leaves behind.

## Installation

Byron needs Python 3.14 or later. Install it from [PyPI](https://pypi.org/project/byron/) with `pip`:

```shell
pip install --upgrade byron
```

A few optional dependencies enable extra features, such as plots, parallel evaluation, and system monitoring (`matplotlib`, `joblib`, `psutil`); get them all with

```shell
pip install --upgrade "byron[all]"
```

The command `byron` (see below) needs only `typer`: `pip install --upgrade "byron[cli]"`.

From within a notebook, run `%pip` in a cell: it installs into the environment of the kernel. Restart the kernel afterwards if Byron was already imported.

```python
%pip install --upgrade "byron[all]"
```
{: .nb-cell}

The latest development version is on [GitHub](https://github.com/cad-polito-it/byron): `git+https://github.com/cad-polito-it/byron.git@alpha`.

## A First Run

Import the package, describe the grammar, and run an evolutionary algorithm. The example below solves the [OneMax](https://github.com/cad-polito-it/byron/blob/alpha/examples/demos/classics/onemax.py) problem, whose individuals are strings of 0 and 1:

```python
import byron

byron.welcome()  # version and settings

NUM_BITS = 100


@byron.fitness_function
def fitness(phenotype: str) -> int:
    return sum(b == '1' for b in phenotype)


macro = byron.g.macro('{v}', v=byron.g.array_parameter('01', NUM_BITS))
top_frame = byron.g.sequence([macro])

evaluator = byron.evaluator.PythonEvaluator(fitness, strip_phenotypes=True, backend=None)
population = byron.ea.simple_ea(top_frame, evaluator, parameters={'max_generation': 200}, max_fitness=NUM_BITS)
```

Run it as any Python program, or paste it into a notebook cell: the code is the same.

```shell
python onemax.py
python -O onemax.py  # without the paranoia checks: faster, see below
```

> **Note on profiles.** A plain `import byron` lets Byron guess how it is used: in a notebook, while developing, or in production (`python -O`). To choose yourself, import a profile instead, e.g. `from byron.notebook import byron`: it sets the log level, the friendly hints about likely mistakes, and the output width. The [profiles](profiles) page shows what each one sets, and why the production profile wants `python -O`; the [paranoia](paranoia) checks that `-O` turns off are explained on their own page.

The folder [`examples/`](https://github.com/cad-polito-it/byron/tree/alpha/examples) of the repository has more: the classic toy problems, assembly for x86-64, ARM64, MIPS, and RISC-V, Go programs, and the PSB2 benchmarks. Their grammars are described with [factories and Python containers](notation). The [terminology](terminology) page explains the terms, and the [data structures](data) page what an individual is made of. The tutorial [`basic.ipynb`](https://github.com/cad-polito-it/byron/blob/alpha/examples/tutorials/basic.ipynb) goes from the import of the package to the first run.

## From the Command Line

A run saves [checkpoints](checkpointing) by default. The command `byron`, available with the `cli` or `all` extra, inspects them:

```shell
byron list [DIRECTORY]   # the checkpoints in a directory, most recent first; plain 'byron' lists the current one
byron show               # a checkpoint and its best individuals
byron export             # the individuals of a checkpoint, one per file, best first
byron operators          # the statistics of the genetic operators
byron picker             # the status of the operator picker
byron time               # the statistics of the evaluation times
byron fitness            # the statistics of the fitness values
byron version            # the version of Byron
byron --help             # all the options
```

The commands that read a single checkpoint (all but `list` and `version`) take it from `--checkpoint FILE` (`-c`) or else use the most recent one in the current directory. The functions behind them are in [the notes of `byron.cli`](src/cli/).

## See Also

* [Profiles](profiles): log level, friendly hints, and output width
* [Checkpoints](checkpointing): saving, loading, and resuming a run
* [Operators](operators): the built-in genetic operators
* [A Notation for Frames](notation): writing a grammar with Python operators
