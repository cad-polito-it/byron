# Invocation

Byron is a Python library: an evolutionary run is a Python script (or a notebook) that describes the grammar, the evaluator and the evolutionary algorithm. The command `byron` only inspects the checkpoints that a run leaves behind.

## Installation

Byron needs Python 3.14 or later. Install it from [PyPI](https://pypi.org/project/byron/) with `pip`:

```shell
pip install --upgrade byron
```

A few dependencies enable optional features, such as plots, parallel evaluation and system monitoring (`matplotlib`, `joblib`, `psutil`); get them all with

```shell
pip install --upgrade "byron[all]"
```

The command `byron` (see below) needs only `typer`: `pip install --upgrade "byron[cli]"`.

The latest development version is on [GitHub](https://github.com/cad-polito-it/byron): `pip install --upgrade git+https://github.com/cad-polito-it/byron.git@alpha`.

## From a script

Import the package, describe the grammar, and run an evolutionary algorithm. This is the [OneMax](https://github.com/cad-polito-it/byron/blob/alpha/examples/demos/classics/onemax.py) problem, whose individuals are strings of 0 and 1:

```python
import byron

byron.welcome()  # version and settings

NUM_BITS = 100


def fitness(genotype: str) -> int:
    return sum(b == '1' for b in genotype)


macro = byron.f.macro('{v}', v=byron.f.array_parameter('01', NUM_BITS))
top_frame = byron.f.sequence([macro])

evaluator = byron.evaluator.PythonEvaluator(fitness, strip_phenotypes=True, backend=None)
population = byron.ea.simple_ea(top_frame, evaluator, parameters={'max_generation': 200}, max_fitness=NUM_BITS)
```

Then run it as any Python program:

```shell
python onemax.py
python -O onemax.py  # without the paranoia checks: faster, see below
```

The folder [`examples/`](https://github.com/cad-polito-it/byron/tree/alpha/examples) of the repository has more: the classic toy problems, assembly for x86-64, ARM64, MIPS and RISC-V, Go programs, and the PSB2 benchmarks. Their grammar is described with [factories and Python containers](notation). The [terminology](terminology) page explains the words, and the [data structures](data) page what an individual is made of.

## From a notebook

The code is the same: `pip install byron` in the environment of the kernel (`%pip install --upgrade byron` in a cell), then

```python
from byron.notebook import byron
```

The `notebook` profile sets a log level and an output width suited to a notebook. The tutorial [`basic.ipynb`](https://github.com/cad-polito-it/byron/blob/alpha/examples/tutorials/basic.ipynb) goes from the import of the package to the first run.

## Profiles

A plain `import byron` lets Byron guess how it is used, but you can choose a [profile](profiles) with the import:

```python
import byron  # let Byron guess
from byron.auto import byron  # let Byron guess (explicitly)
from byron.debug import byron  # still hacking the grammar/evaluator
from byron.notebook import byron  # playing in a Jupyter notebook
from byron.production import byron  # real runs with 'python -O'
```

The [profiles](profiles) page tells what each one sets, and why the production profile wants `python -O`. The [paranoia](paranoia) checks that `-O` turns off are explained in their own page.

## From the command line

A run saves [checkpoints](checkpointing) by default. The command `byron`, installed with the package (with the `cli` or `all` extra), looks into them:

```shell
byron list [DIRECTORY]   # the checkpoints in a directory, most recent first (the default)
byron show               # a checkpoint and its best individuals
byron export             # the individuals of a checkpoint, one per file, best first
byron operators          # the statistics of the genetic operators
byron picker             # the status of the operator picker
byron time               # the statistics of the evaluation times
byron fitness            # the statistics of the fitness values
byron version            # the version of Byron
byron --help             # all the options
```

The other commands take the checkpoint with `--checkpoint FILE` (`-c`), or the most recent one in the current directory. The functions behind them are in [the notes of `byron.cli`](src/cli/).

## See also

* [Profiles](profiles): log level, friendly hints and output width
* [Checkpoints](checkpointing): saving, loading and resuming a run
* [Operators](operators): the built-in genetic operators
* [A notation for frames](notation): writing a grammar with Python lists, sets and operators
