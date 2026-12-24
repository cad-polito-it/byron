# list_checkpoints

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 24-Dec-2026 12:55:07 |
| **Commit** | [`12a1bf8`](https://github.com/cad-polito-it/byron/commit/12a1bf81ff14415007b703fa8617a1272e9fe748) *feat(cli): pick the most recent checkpoint by time, then generation* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

The command `byron list`: lists the checkpoints in a directory (the current one by default), most recent first (by modification time, then generation and name, see [`_recency`](_recency.md)), in a table with the file, the generation, the size, the best fitness, the version of Byron and the modification time. With `--recursive`, the subdirectories too. It fails if the directory does not exist, and logs a message if there are no checkpoints.

## Pseudocode

```text
if directory is not a directory: fail                                              # [1]
candidates ← its files, recursively if asked                                       # [2]
found ← [(path, data)] for those that are checkpoints (_read)                       # [2]
if found = ∅: log "no checkpoints"; return                                         # [3]
sort found by _recency, most recent first                                          # [4]
table ← columns File, Gen, Size, Best, Byron, Modified                              # [5]
for each (path, data): add a row                                                   # [6]
print the table on the console of Byron                                            # [7]
```

## Implementation

```python
@app.command('list')
def list_checkpoints(
    directory: Annotated[Path, typer.Argument(help="Directory to search.")] = Path('.'),
    recursive: Annotated[bool, typer.Option('--recursive', '-r', help="Search the subdirectories too.")] = False,
) -> None:
    # [step 1]
    if not directory.is_dir():
        _fail(f"No such directory {directory}: expected a directory to search")
    # [step 2]
    candidates = (p for p in (directory.rglob('*') if recursive else directory.iterdir()))
    found = [(p, d) for p in candidates if (d := _read(p)) is not None]
    # [step 3]
    if not found:
        byron_logging.info("No checkpoints in %s", directory)
        return
    # [step 4]
    found.sort(key=lambda pd: _recency(*pd), reverse=True)
    # [step 5]
    # the names are never cut, the other columns shrink
    table = Table(title=f"Checkpoints in {directory}")
    table.add_column('File', no_wrap=True, min_width=max(len(str(p.relative_to(directory))) for p, _ in found))
    for column in ('Gen', 'Size', 'Best', 'Byron', 'Modified'):
        table.add_column(column, justify='right' if column in ('Gen', 'Size') else 'left', no_wrap=True)
    # [step 6]
    for path, data in found:
        modified = datetime.fromtimestamp(path.stat().st_mtime).strftime('%Y-%m-%d %H:%M')
        table.add_row(
            str(path.relative_to(directory)),
            str(data['generation']),
            str(len(data['individuals'])),
            str(_best(data)),
            data.get('byron_version', '?'),
            modified,
        )
    # [step 7]
    byron_logging._console.print(table)
```
