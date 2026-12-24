# list_checkpoints

Function.

| | |
| --- | --- |
| Source | `cli.py` |
| Code last changed | `dc9183f`, 2026-12-20, version 0.8a2.dev0 (feat(cli): add the byron command to list, show and export checkpoints) |
| Page written | 2026-12-24 |

## Overview

The command `byron list`: lists the checkpoints in a directory (the current one by default), most recent first, in a table with the file, the generation, the size, the best fitness, the version of Byron and the modification time. With `--recursive`, the subdirectories too. It fails if the directory does not exist, and logs a message if there are no checkpoints.

## Pseudocode

```text
if directory is not a directory: fail                                              # [1]
candidates ← its files, recursively if asked                                       # [2]
found ← [(path, data)] for those that are checkpoints (_read)                       # [2]
if found = ∅: log "no checkpoints"; return                                         # [3]
sort found by modification time, most recent first                                 # [4]
table ← columns File, Gen, Size, Best, Byron, Modified                              # [5]
for each (path, data): add a row                                                   # [6]
print the table on the console of Byron                                            # [7]
```

## Implementation

```python
@app.command('list')
def list_checkpoints(directory=Path('.'), recursive=False) -> None:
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
    found.sort(key=lambda pd: pd[0].stat().st_mtime, reverse=True)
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
