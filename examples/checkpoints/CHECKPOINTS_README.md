# Checkpoint examples

At the end of each generation, the EAs save the full status of the run in `checkpoint_{generation}.json` and, once it is saved, delete the checkpoint of the previous generation; `resume=True` resumes the latest one. The files are JSON, written through `Jsonable` (`byron.classes.jsonable`). See `docs/checkpointing.md` for the details.

| Script | What it shows |
|---|---|
| `multi_session_evolution.py` | One run across several sessions: each execution resumes the latest checkpoint and evolves a few more generations. |
| `checkpoint_example.py` | Saving and loading by hand: milestones from a callback, the final population, the best individuals, and seeding a new run with them. |

## Running

```shell
uv run python multi_session_evolution.py           # a session of 10 generations; run it again to go on
uv run python multi_session_evolution.py -g 25     # a session of 25 generations
uv run python multi_session_evolution.py --status  # what the latest checkpoint holds
uv run python multi_session_evolution.py --reset   # delete the checkpoints, to start over
uv run python checkpoint_example.py                # writes its files in output/
```

Both scripts work in their own folder, whatever the current directory: `multi_session_evolution.py` keeps its checkpoints in `checkpoints/`, where there is always exactly one, the latest; `checkpoint_example.py` writes `best3_{generation}.json`, `best5.json` and `final.json.gz` in `output/`.

## The functions

All in `byron.ea`:

- `simple_ea(..., checkpoint_file=..., resume=...)`, and the same for `vanilla_ea` and `topk_tournament_ea`: automatic checkpoints, and resuming.
- `save_checkpoint(population, filename)` and `load_checkpoint(filename, top_frame)`: the full status of a run, by hand.
- `save_individuals(population, filename, top_n=..., indices=...)` and `load_individuals(filename, top_frame)`: some individuals only, without the state of the run.

The grammar, the fitness function and the evaluator are never saved: build them again, by the same code, before loading.
