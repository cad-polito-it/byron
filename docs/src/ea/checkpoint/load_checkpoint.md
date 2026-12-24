# load_checkpoint

| 🖌️ |  |
| --- | --- |
| **Source** | [`ea/checkpoint.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/ea/checkpoint.py) |
| **Code time** | 16-Dec-2026 19:20:37 |
| **Commit** | [`a20d522`](https://github.com/cad-polito-it/byron/commit/a20d522a6ba9ff1dae1489b240f292731f18878f) *feat!: rewrite logging on Rich, merge the EAs into simple_ea, add $stripped* |
| **Doc time** | 24-Dec-2026 14:00:13 |

## Overview

Loads the status of a population to resume its run. The grammar must be built again, by the same code, before loading (see [`Population.from_json`](../../classes/population/Population.md) for what happens if it differs). If the name contains symbols, such as `{generation}`, the latest existing file it matches is loaded (see [`Checkpointer.latest`](Checkpointer.md)); `None` stands for the global option `$checkpoint_file`, or `checkpoint_{generation}.json`.

With `restore_state=False` the random generator and the statistics of the operators are not restored, but the counters of the ids are, so that new ids never clash. It raises [`ByronError`](../../user_messages/exception/ByronError.md) for a bad name, or when no file matches a name with symbols; a fixed name that does not exist is not checked, and the open of the file raises `FileNotFoundError`. It raises [`SerializationError`](../../classes/jsonable/SerializationError.md) if the file does not hold a population.

## Pseudocode

```text
template ← _template(filename)                                       # [1]
filename ← latest file matching template if it has symbols, else Path(template)   # [2]
if filename = None: fail "no checkpoint to load"                     # [3]
population ← Population(top_frame)                                   # [4]
if restore_state: population.load_json(filename)                     # [5]
else: data ← load_status(filename); keep only state.counters; population.from_json(data)   # [6]
log at info                                                          # [7]
return population                                                    # [8]
```

## Implementation

```python
def load_checkpoint(filename: str | Path | None, top_frame: type, *, restore_state: bool = True) -> Population:
    # [step 1]
    template = _template(filename)
    # [step 2]
    # a template with symbols is looked up on disk
    filename = Checkpointer(template, 'Checkpoint').latest if _fields(template) else Path(template)
    # [step 3]
    if filename is None:
        raise ByronError(f"Checkpoint: No checkpoint to load: expected a file named {template}")
    # [step 4]
    # the grammar is the one currently built
    population = Population(top_frame)
    # [step 5]
    # the complete state, random generator and operator statistics included
    if restore_state:
        population.load_json(filename)
    # [step 6]
    # only the counters of the ids survive
    else:
        data = Population.load_status(filename)
        if isinstance(data, dict):
            data['state'] = {'counters': (data.get('state') or dict()).get('counters', dict())}
        population.from_json(data)
    # [step 7]
    byron_logging.info(
        "Checkpoint: Loaded population (gen %s, %s individuals) from %s",
        population.generation,
        len(population),
        filename,
    )
    # [step 8]
    return population
```
