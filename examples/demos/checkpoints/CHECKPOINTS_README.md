> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Checkpoint examples

At the end of each generation, the EAs save the full status of the run in `checkpoint_{generation}.json` and, once it is saved, delete the checkpoint of the previous generation; `resume=True` resumes the latest one. The files are JSON, written through `Jsonable` (`byron.classes.jsonable`). See `docs/checkpointing.md` for the details.

| Script | What it shows |
|---|---|
| `multi_session_evolution.py` | One run across several sessions: each execution resumes the latest checkpoint and evolves a few more generations. |
| `checkpoint_example.py` | Saving and loading by hand: milestones from a callback, the final population, and seeding a new run with its best individuals. |

## Running

```shell
uv run python multi_session_evolution.py           # a session of 10 generations; run it again to go on
uv run python multi_session_evolution.py -g 25     # a session of 25 generations
uv run python multi_session_evolution.py --status  # what the latest checkpoint holds
uv run python multi_session_evolution.py --reset   # delete the checkpoints, to start over
uv run python checkpoint_example.py                # writes its files in output/
```

Both scripts work in their own folder, whatever the current directory: `multi_session_evolution.py` keeps its checkpoints in `checkpoints/`, where there is always exactly one, the latest; `checkpoint_example.py` writes `milestone_{generation}.json`, `final.json` and `final.json.gz` in `output/`.

## The functions

All in `byron.ea`:

- `simple_ea(..., checkpoint_file=..., resume=...)`: automatic checkpoints, and resuming; the name is a template of the symbols of `CHECKPOINT_SYMBOLS`, such as `{generation}` or `{date}`.
- `save_checkpoint(population, filename)` and `load_checkpoint(filename, top_frame)`: the full status of a run, by hand.
- `load_checkpoint(filename, top_frame, restore_state=False)`: a saved population, to take individuals from, leaving the state of the current run alone.

The grammar, the fitness function and the evaluator are never saved: build them again, by the same code, before loading.
