# Checkpoints

Byron saves the whole state of a run at the end of each generation, so that the run can be stopped, by choice or by accident, and resumed later, possibly in another process or on another machine, exactly where it left off. Checkpoints are JSON files, written through the [`Jsonable`](src/classes/jsonable/Jsonable.md) interface (`byron.classes.jsonable`), readable without Byron.

## How It Works

At the end of each generation, [`simple_ea`](src/ea/simple_ea/simple_ea.md) saves the full state of the run in a new file, `checkpoint_{generation}.json`: `checkpoint_0.json`, `checkpoint_1.json`, and so on. Once the checkpoint of a generation is saved, the one of the previous generation is deleted, so the disk always holds exactly one checkpoint, the latest; if saving fails, the previous checkpoint is kept.

```python
top_frame = my_grammar()  # build the grammar, as usual
evaluator = make_evaluator()  # and the evaluator

# saves checkpoint_0.json, then checkpoint_1.json (deleting checkpoint_0.json), ...
population = byron.ea.simple_ea(top_frame, evaluator, parameters={'max_generation': 100})

# later, possibly in another process: Build the grammar again, then resume
population = byron.ea.simple_ea(top_frame, evaluator, parameters={'max_generation': 200}, resume=True)
```

A run that does not resume starts by deleting the existing checkpoints that match its checkpoint name, with an INFO message for each: Copy or rename a checkpoint you want to keep. Resume a run with `resume=True`. A resumed run goes on exactly as the uninterrupted run would have (but see known bug M13 in `extras/known-bugs.md` for runs in different processes).

## Options

- `checkpoint_file` names the checkpoints. The name is a `str.format` template filled with the symbols below, eg. `{generation}`, the generation; when the name of a checkpoint differs from the previous one, the previous file is deleted once the new one is saved, while, if the name has no symbols, the file is simply replaced at each generation. A file whose name ends with `.gz` is compressed with gzip. `None`, `False`, or `''` saves no checkpoints. A malformed name, or an unknown symbol, stops the run at once with an error.
- `resume=True` resumes from the latest checkpoint among the files that match the name: the one with the highest generation, if the name contains `{generation}`, and, among equals, the most recently modified; `resume='some/file.json'` resumes from the given one.
- The default name is the global option `$checkpoint_file`, `checkpoint_{generation}.json` in the current directory. [`byron.g.set_global_option('$checkpoint_file', 'runs/exp1_{generation}.json.gz')`](src/grammar/defaults/set_global_option.md) changes it for every run; `byron.g.set_global_option('$checkpoint_file', None)` turns checkpoints off by default (the test suite does so).
- A checkpoint that cannot be saved produces a warning, and the run goes on. Each checkpoint is first written to a temporary file and renamed only when complete, so a failure never leaves a truncated checkpoint or replaces a good one.

### Symbols in the Name

The name of a checkpoint is a [`str.format`](https://docs.python.org/3/library/string.html#formatstrings) template; the symbols are filled in when the file is saved, and listed in `byron.ea.CHECKPOINT_SYMBOLS`:

| Symbol | Value | Example |
| --- | --- | --- |
| `generation` | the generation of the population | `7` |
| `size` | the number of individuals | `30` |
| `now` | the current `datetime`, for any format, eg. `{now:%Y%m%d}` | `20261216` |
| `date` | today's date | `2026-12-16` |
| `time` | the current time, without colons | `13-05-59` |
| `datetime` | both `date` and `time` | `2026-12-16_13-05-59` |
| `timestamp` | the Unix time, in seconds | `1797422759` |
| `pid` | the id of the process | `4242` |
| `host` | the network name of the computer | `lab-07` |
| `version` | the version of Byron | `0.8a1.dev68` |

Format specifications work as usual: `run_{generation:04d}.json` gives `run_0007.json`. Write {% raw %}`{{` and `}}`{% endraw %} for literal braces.

```python
# eg. runs/exp1_lab-07_0007.json
population = byron.ea.simple_ea(top_frame, evaluator, checkpoint_file='runs/exp1_{host}_{generation:04d}.json')
```

## What Is Saved

A checkpoint is always the whole state of a run, the population saved with `save_json`; there is no option to leave anything out:

- the format, the version of Byron, and the description of the grammar (from the top frame; see `byron.g.signature`);
- the generation, the extra parameters, and `population.ea_state`, where the EAs keep what they need to resume. For example, [`simple_ea`](src/ea/simple_ea/simple_ea.md) saves there the states of its [`OperatorPicker`](src/ea/operator_picker/OperatorPicker.md) and [`ParameterPicker`](src/ea/parameter_picker/ParameterPicker.md), in `operator_picker` and `parameter_picker`, and, since December 22, 2026, the arguments of the operator picker, in `operator_picker_init`, so that [`Population.picker_stats`](src/classes/population/Population.md) can show the status of the picker. A checkpoint saved before December 21, 2026, holds the state of the `Estimator` (the predecessor of the two pickers) instead and resumes with fresh pickers. The totals of the run are in `run`: the time, the evaluations, the outcomes of the operators, and the machines used, so that the statistics at the end of a resumed run cover all its sessions, without the pauses in between. A checkpoint without `run`, saved before December 27, 2026, still resumes, but the totals start from there;
- each individual: its nodes, in order, each naming its element by its number in the grammar description, with its children and the values of its parameters; its fitness, age, and lineage (parents by id); and its phenotype, for the reader and the command line;
- the state of the run: the random generator, the global counters of nodes, parameters, and individuals, and the statistics of the operators.

The description of the grammar names the functions of the checks with their module. So, a checkpoint saved before December 25, 2026, when `byron.framework` became `byron.grammar`, still loads, but with a warning that the grammar differs.

Classes and functions are never saved: The grammar, the fitness function, and the evaluator must be built again, by the same code, before loading.

## Saving and Loading by Hand

The functions to save and load checkpoints are in `byron.ea` (module `byron.ea.checkpoint`, also available as `byron.checkpoint`).

- [`byron.ea.save_checkpoint(population, filename=None)`](src/ea/checkpoint/save_checkpoint.md) saves a checkpoint at any time, always complete. The symbols in the name are filled in for the population, eg. `{generation}` with its generation; without a name, it uses `$checkpoint_file`. With a name ending with `.gz`, the file is compressed.
- [`byron.ea.load_checkpoint(filename, top_frame, *, restore_state=True)`](src/ea/checkpoint/load_checkpoint.md) loads a checkpoint into a new [`Population`](src/classes/population/Population.md). Given a name with symbols, it loads the latest file that matches; `None` stands for `$checkpoint_file`. With `restore_state=False`, it leaves the random generator and the statistics of the operators alone, eg. to inspect a checkpoint in the middle of another run, or to take individuals from the checkpoint.

A `Population` is [`Jsonable`](src/classes/jsonable/Jsonable.md) (see below), so a checkpoint is just a population saved to JSON. To keep only some individuals, take them from a population: eg. `population.individuals[:5]` are the five fittest when it is sorted, as the EAs return it.

```python
# the whole run, compressed
byron.ea.save_checkpoint(population, 'final.json.gz')

# later: inspect the latest checkpoint of a run, without disturbing anything
population = byron.ea.load_checkpoint('checkpoint_{generation}.json', top_frame, restore_state=False)
print(population.generation, population[0].fitness)

# seed a new run with the five best individuals of an old one
old = byron.ea.load_checkpoint('final.json.gz', top_frame, restore_state=False)
seed = byron.C.Population(top_frame)
seed += old.individuals[:5]
population = byron.ea.simple_ea(top_frame, evaluator, parameters={'max_generation': 50}, population=seed)
```

## Recipes

### Milestones from a Callback

[`simple_ea`](src/ea/simple_ea/simple_ea.md) calls `checkpoint_callback(population, generation)` after saving the checkpoint of each generation. Give the files saved by the callback names that do not match `checkpoint_file`, or they would be taken for checkpoints of the run.

```python
def milestone(population, generation):
    if generation % 50 == 0:
        byron.ea.save_checkpoint(population, f'milestone_{generation}.json')


population = byron.ea.simple_ea(top_frame, evaluator, parameters={'max_generation': 500}, checkpoint_callback=milestone)
```

### Several Sessions

Run a few generations at a time, each session resuming the previous one: `examples/demos/checkpoints/multi_session_evolution.py` shows how, and adds the options `--status` and `--reset`. The same pattern fits batch jobs with a time limit: Each job resumes the latest checkpoint and raises `max_generation`; a job killed in the middle of a generation loses only that generation.

```python
template = 'runs/exp1_{generation}.json'
resume = any(Path('runs').glob('exp1_*.json'))
population = byron.ea.simple_ea(
    top_frame, evaluator, parameters={'max_generation': 1000}, checkpoint_file=template, resume=resume
)
```

### Reading a Checkpoint Without Byron

A checkpoint is plain JSON: The phenotypes of the individuals, their fitness, and their lineage can be read with any tool.

```python
data = json.loads(Path('checkpoint_42.json').read_text())
print(data['generation'], data['individuals'][0]['fitness'])
print(data['individuals'][0]['phenotype'])
```

## The Command Line

The command `byron`, installed with the extra `cli` (`pip install 'byron[cli]'`; in the repository, `uv run byron`), inspects checkpoints, saves their individuals, and plots them. It needs no grammar written in Python (`x = byron.g.…`): Each checkpoint holds its grammar (from the top frame, as described by `byron.g.signature`) with the population and the phenotypes, and the command takes the grammar from the file it reads, so checkpoints of different grammars can be inspected side by side.

```shell
byron                                     # list the checkpoints in the current directory
byron list runs -r                        # ... in runs/ and its subdirectories
byron show                                # the most recent checkpoint here, and its 10 best individuals
byron show -c 'run_{generation}.json' -n 0   # the latest match of a template, all its individuals
byron operators                           # the statistics of the genetic operators
byron picker                              # the status of the operator picker (--inactive: also those that cannot be picked)
byron time                                # the statistics of the evaluation times
byron fitness                             # the statistics of the fitness values
byron export -t go -c checkpoint_42.json -o best --best 5
byron export -c checkpoint_42.json -o picked --id 812 --id 907 --name 'ind_{id}.go'
byron export -ff -c checkpoint_42.json -o plots -b 3      # the 3 best, as forests (PNG)
byron export -fl -c checkpoint_42.json -o plots -t svg    # all, as linear GP (LGP) genomes, in SVG
byron version
```

The checkpoint is given by `--checkpoint`/`-c`; without it, the command takes the most recent one in the current directory (the latest modification time, then the highest generation), and the others are logged (INFO) as ignored. `byron operators`, `picker`, `time`, and `fitness` print the tables of [`byron.status.operators_stats`](src/status/operators_stats.md), [`Population.picker_stats`](src/classes/population/Population.md), `time_stats`, and `fitness_stats` from what the checkpoint holds; the last two need a checkpoint saved by [`simple_ea`](src/ea/simple_ea/simple_ea.md), which stores the statistics of the evaluator.

`byron export` writes one file per individual, best first, and an `index.csv` with the rank, id, fitness, birth, age, and operator of each, in the directory given by `--output`/`-o`, the current one if omitted. `--format`/`-f` chooses what each file holds: `src`, the phenotype (the default), or `forest` or `lgp`, the image of the individual as `as_forest` and `as_lgp` draw it; a prefix is enough, so `-ff` is `--format forest`. The nodes are numbered in the order of the phenotype (`n1`, `n2`, …), as in the canonic form that the evaluators dump; `--no-normalize` keeps the ids of the checkpoint. The files are named `individual_{rank:03d}_{id}` (`individual_{rank:03d}_{id}_forest` or `_lgp` for images), with the extension given by `--type`/`-t` (by default `txt`, or `png` for images; `go` and `.go` are the same, and `''` means no extension). `--name` gives the whole name instead, as a template of `rank`, `id`, and `generation`; it sets the type to `''`, so a `--type` given with it is ignored, with a warning. Existing files are not overwritten without `--force`. The images are drawn from the checkpoint alone: the genome is rebuilt from the saved nodes, and the texts of the macros from the description of the grammar the checkpoint holds. A file without phenotypes, written by an older Byron, is refused: Load it and save it again with [`save_checkpoint`](src/ea/checkpoint/save_checkpoint.md). `byron --help` and `byron COMMAND --help` (or `-h`) list all the options.

## A Different Machine

A checkpoint records the hardware of the machine, ie. the processor, the cores, and the memory, but not its network name. When a run is resumed on different hardware, `simple_ea` logs a WARNING: The run goes on as usual, but its final statistics on time mix measures that cannot be compared, and could be meaningless. The number of machines is shown with them. Machines with the same hardware, such as the nodes of a cluster, give no warning.

## A Different Grammar

Each individual records the digest of the signature of its grammar in its genome (`individual.signature`), and a population warns when it receives individuals of a different grammar. Loading a checkpoint saved with a different grammar also produces a warning that lists the differences, eg. `#3 macro 'add r{r}': text 'add r{r}' → 'add {r}'`. Individuals are then rebuilt with the elements of the current grammar, matched by number, and those that cannot be rebuilt, or are not valid, are dropped with a warning.

## `Jsonable`

[`Population`](src/classes/population/Population.md) is a [`Jsonable`](src/classes/jsonable/Jsonable.md) (`byron.classes.jsonable`): It provides `to_json`, which returns its state as JSON-able data, and `from_json`, which restores that state into a new population. It serializes its individuals by calling their own `to_json` and `from_json`, which in turn call those of their parameters, ages, and fitness values. Individuals, parameters, [`Age`](src/classes/individual/Age.md), the operator [`Statistics`](src/registry/Statistics.md), the two pickers of [`simple_ea`](src/ea/simple_ea/simple_ea.md), and the random generator [`Randy`](src/randy/main/Randy.md) are all `Jsonable`.

Every `Jsonable` can be saved and loaded on its own: `obj.save_json(filepath)` and `obj.load_json(filepath)`, which use `byron-status.json` by default; they propagate the `NotImplementedError` of a class that does not define `to_json` or `from_json`, with the name of the class and of the file. They wrap the only two functions that know the file format, `save_status` and `load_status`; to use another format, override them, together with `DEFAULT_FILENAME`, in a subclass or in `Jsonable` itself. A user-defined parameter whose value is not a JSON value must define its own `to_json` and `from_json`.

## See Also

- `examples/demos/checkpoints/multi_session_evolution.py`: one run across several sessions.
- `examples/demos/checkpoints/checkpoint_example.py`: saving and loading by hand, and seeding a new run.
- `docs/data.md`: the data structure of individuals, which checkpoints save.
