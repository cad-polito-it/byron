# Checkpoints

Byron saves the whole status of a run at the end of each generation, so that the run can be stopped, by choice or by accident, and resumed later, possibly in another process or on another machine, exactly where it left off. Checkpoints are JSON files, written through the `Jsonable` interface (`byron.classes.jsonable`), readable without Byron.

## How it works

At the end of each generation, every EA (`vanilla_ea`, `simple_ea` and `topk_tournament_ea`) saves the full status of the run in a new file, `checkpoint_{generation}.json`: `checkpoint_1.json`, `checkpoint_2.json`, and so on. Once the checkpoint of a generation is saved, the one of the previous generation is deleted, so the disk always holds exactly one checkpoint, the latest; if saving fails, the previous checkpoint is kept.

```python
top_frame = my_grammar()  # build the grammar, as usual
evaluator = make_evaluator()  # and the evaluator

# saves checkpoint_0.json, then checkpoint_1.json (deleting checkpoint_0.json), ...
population = byron.ea.simple_ea(top_frame, evaluator, max_generation=100)

# later, possibly in another process: build the grammar again, then resume
population = byron.ea.simple_ea(top_frame, evaluator, max_generation=200, resume=True)
```

A run does not start if a checkpoint already exists: it stops at once with an error, so that a previous run is never overwritten by mistake. Resume it with `resume=True`, or remove the file to start over. A resumed run goes on exactly as the uninterrupted run would have (but see known bug M13 for runs in different processes).

## Options

- `checkpoint_file` names the checkpoints. `{generation}` in the name is replaced by the generation, and the file of the previous generation is deleted once the new one is saved; a name without `{generation}` is simply replaced at each generation. A name that ends with `.gz` is compressed with gzip. `None` or `False` saves no checkpoints.
- `resume=True` resumes from the latest checkpoint, the one with the highest generation; `resume='some/file.json'` resumes from the given one.
- The default name is the global option `$checkpoint_file`, `checkpoint_{generation}.json` in the current directory. `byron.f.set_global_option('$checkpoint_file', 'runs/exp1_{generation}.json.gz')` changes it for every run; `byron.f.set_global_option('$checkpoint_file', None)` turns checkpoints off by default (the test suite does so).
- A checkpoint that cannot be saved produces a warning, and the run goes on. Files are written to a temporary file first, and renamed only when complete, so a failure never leaves a truncated checkpoint, nor replaces a good one.

## What is saved

A checkpoint is the population saved with `save_json`:

- the format, the version of Byron, and the description of the grammar (see `byron.f.signature`);
- the generation, the extra parameters, and `population.ea_state`, where the EAs keep what they need to resume (e.g. the state of the `Estimator` of `simple_ea`);
- each individual: its nodes, in order, each naming its element by its number in the grammar description, with its children and the values of its parameters; its fitness, age and lineage (parents by id); and its phenotype, for the reader only;
- the state of the run: the random generator, the global counters of nodes, parameters and individuals, and the statistics of the operators.

Classes and functions are never saved: the grammar, the fitness function and the evaluator must be built again, by the same code, before loading.

## Saving and loading by hand

All the functions are in `byron.ea` (module `byron.ea.checkpoint`, also available as `byron.checkpoint`).

- `byron.ea.save_checkpoint(population, filename=None, *, phenotypes=True)` saves a checkpoint at any time. `{generation}` in the name is replaced by the generation of the population; without a name, it uses `$checkpoint_file`. `phenotypes=False` leaves out the phenotypes, making the file smaller.
- `byron.ea.load_checkpoint(filename, top_frame, *, restore_state=True)` loads a checkpoint into a new `Population`. A name with `{generation}`, or `None`, loads the latest one. With `restore_state=False`, it leaves the random generator and the statistics of the operators alone, e.g. to inspect a checkpoint in the middle of another run.
- `byron.ea.save_individuals(population, filename, *, indices=None, top_n=None, phenotypes=True)` saves only some individuals: those at the given `indices`, in that order, or the first `top_n`, the fittest when the population is sorted, as the EAs return it. The file has the format of a checkpoint, but without the state of the run, so a run cannot be resumed from it.
- `byron.ea.load_individuals(filename, top_frame)` returns the list of individuals of such a file, or of a checkpoint, and never touches the random generator or the statistics of the operators.

```python
# the five best individuals, and the whole run, compressed and without phenotypes
byron.ea.save_individuals(population, 'best5.json', top_n=5)
byron.ea.save_checkpoint(population, 'final.json.gz', phenotypes=False)

# later: inspect the latest checkpoint of a run, without disturbing anything
population = byron.ea.load_checkpoint('checkpoint_{generation}.json', top_frame, restore_state=False)
print(population.generation, population[0].fitness)

# seed a new run with the best individuals of an old one
seed = byron.C.Population(top_frame)
seed += byron.ea.load_individuals('best5.json', top_frame)
population = byron.ea.simple_ea(top_frame, evaluator, max_generation=50, population=seed)
```

## Recipes

### Milestones from a callback

`simple_ea` and `topk_tournament_ea` call `checkpoint_callback(population, generation)` after saving the checkpoint of each generation. Use names that do not match `checkpoint_file`, or the files would be taken for checkpoints of the run.

```python
def milestone(population, generation):
    if generation % 50 == 0:
        byron.ea.save_individuals(population, f'best10_{generation}.json', top_n=10)


population = byron.ea.simple_ea(top_frame, evaluator, max_generation=500, checkpoint_callback=milestone)
```

### Several sessions

Run a few generations at a time, each session resuming the previous one: `examples/checkpoints/multi_session_evolution.py` does it, with `--status` and `--reset`. The same pattern fits batch jobs with a time limit: each job resumes the latest checkpoint and raises `max_generation`; a job killed in the middle of a generation loses only that generation.

```python
template = 'runs/exp1_{generation}.json'
resume = any(Path('runs').glob('exp1_*.json'))
population = byron.ea.simple_ea(top_frame, evaluator, max_generation=1000, checkpoint_file=template, resume=resume)
```

### Reading a checkpoint without Byron

A checkpoint is plain JSON: the phenotypes of the individuals, their fitness and lineage can be read with any tool.

```python
data = json.loads(Path('checkpoint_42.json').read_text())
print(data['generation'], data['individuals'][0]['fitness'])
print(data['individuals'][0]['phenotype'])
```

## A different grammar

Each individual records the digest of the signature of its grammar in its genome (`individual.signature`), and a population warns when it receives individuals of a different grammar. Loading a checkpoint saved with a different grammar also produces a warning that lists the differences, e.g. `#3 macro 'add r{r}': text 'add r{r}' → 'add {r}'`. Individuals are then rebuilt with the elements of the current grammar, matched by number, and those that cannot be rebuilt, or are not valid, are dropped with a warning.

## `Jsonable`

`Population` is a `Jsonable` (`byron.classes.jsonable`): it provides `to_json`, its state as JSON-able data, and `from_json`, which restores that state into a new population. It serializes its individuals by calling their own `to_json` and `from_json`, which in turn call those of their parameters, ages and fitness values. Individuals, parameters, `Age`, the operator `Statistics`, the `Estimator` and the random generator `Randy` are all `Jsonable`.

Every `Jsonable` can be saved and loaded on its own: `obj.save_json(filepath)` and `obj.load_json(filepath)`, by default to `byron-status.json`; they propagate the `NotImplementedError` of a class that does not define `to_json` or `from_json`, with the name of the class and of the file. They wrap the only two functions that know the file format, `save_status` and `load_status`; to use another format, override them, together with `DEFAULT_FILENAME`, in a subclass or in `Jsonable` itself. A user-defined parameter whose value is not a JSON value must define its own `to_json` and `from_json`.

## See also

- `examples/checkpoints/multi_session_evolution.py`: one run across several sessions.
- `examples/checkpoints/checkpoint_example.py`: saving and loading by hand, and seeding a new run.
- `docs/data.md`: the data structure of individuals, which checkpoints save.
