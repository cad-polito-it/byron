# Invocation

Byron is a Python library: An evolutionary run is a Python script (or a notebook) that describes the grammar, the evaluator, and the evolutionary algorithm. The command `byron` only inspects what a run leaves behind: the checkpoints, and the individuals that caused problems.

## Installation

Byron needs Python 3.13 or later. Install it from [PyPI](https://pypi.org/project/byron/) with `pip`:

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

A run saves [checkpoints](checkpointing) by default, and, if the evaluator was asked to, the individuals that cause [problems](problems). The command `byron`, available with the `cli` or `all` extra, inspects both types of files:

```shell
byron              # the files of both types in the current directory
byron checkpoint   # the checkpoints; 'byron cp' for short
byron problems     # the files of problems; 'byron p' for short
byron version      # the version of Byron
```

The files are in alphabetic order. The dimmed ones are ignored by default: without `--file FILE` (`-f`), an action reads the most recent file of its type.

What to do is a flag, one at most, the same for the two commands:

| Action | Short | Effect |
| --- | --- | --- |
| `--list` | `-l` | list the individuals in the file, best first |
| `--export NUM` | `-e` | save an individual, as a program |
| `--export-all` | `-ea` | save all of them, one per file |
| `--export-lgp NUM` | `-el` | save the image of an individual, as linear GP (LGP) |
| `--export-forest NUM` | `-ef` | save the image of an individual, as a forest |

`NUM` is the id of the individual (`i42`, or just `42`) or its number in the list (`n1` is the first one).

The name of the output file is given by `--output` (`-o`), where `%d` is the id, and its directory, created if needed, by `--output-dir` (`-O`). The default is `individual-%d.txt` in the current directory, with the extension of the evaluated file if it is known, and `individual-%d-lgp.png` or `individual-%d-forest.png` for images. A name that starts with a dot is only the extension: `-o .py`. Existing files are not overwritten without `--force`.

```shell
byron cp -l                      # the individuals of the most recent checkpoint
byron cp -e n1 -o best.go        # the best one
byron cp -ea -f old.json -O out  # all the individuals of a checkpoint, in out/
byron p -e 42 -re                # individual 42, with what went wrong as comments
```

`byron checkpoint` also shows the [statistics of the run](checkpointing) (`--operators`, `--picker`, `--time`, `--fitness`), and `byron problems` the [slowest individuals](problems) (`--slowest`). The option `-h` lists everything.

The functions behind the commands are in [the notes of `byron.cli`](src/cli/).

## See Also

* [Profiles](profiles): log level, friendly hints, and output width
* [Checkpoints](checkpointing): saving, loading, and resuming a run
* [Problems](problems): saving the individuals whose evaluation fails, or is suspicious
* [Operators](operators): the built-in genetic operators
* [A Notation for Frames](notation): writing a grammar with Python operators
