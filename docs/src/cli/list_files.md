# list_files

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 27-Dec-2026 16:03:12 |
| **Commit** | [`7494224`](https://github.com/cad-polito-it/byron/commit/7494224b9b71c142c5263060da970ba593dcb94b) *feat(python): make Byron compatible with Python 3.13* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 16:03:12 |

## Overview

Plain `byron`, and its commands without an action: lists the files with the given formats in the current directory ([`_find`](_find.md)), in alphabetic order, in a table with the file name, its size ([`_file_size`](_file_size.md)), the modification time, the type and the number of individuals ([`_records`](_records.md)). The files that are ignored without `--file`, i.e., all but the most recent one of each type, are dimmed. The title has the whole path of the directory, with `~` for the home directory.

## Implementation

```python
def list_files(*formats: str) -> None:
    found = _find(*formats)
    if not found:
        byron_logging.info("No %s in the current directory", ' or '.join(_TYPES[f] for f in formats))
        return
    # the first of each type, as the most recent ones come first
    defaults = {d['format']: p for p, d in reversed(found)}
    # the whole path, but for the home directory
    here = Path.cwd()
    directory = Path('~', here.relative_to(Path.home())) if here.is_relative_to(Path.home()) else here
    table = Table(title=f"Byron files in {escape(str(directory))}", caption="dimmed: ignored, unless named with --file")
    # the names are never cut, the other columns shrink
    table.add_column('Filename', no_wrap=True, min_width=max(len(p.name) for p, _ in found))
    for column in ('Size', 'Modified', 'Type', 'Individuals'):
        table.add_column(column, justify='right' if column in ('Size', 'Individuals') else 'left', no_wrap=True)
    for path, data in sorted(found, key=lambda pd: (pd[0].name.lower(), pd[0].name)):
        status = path.stat()
        table.add_row(
            escape(path.name),
            _file_size(status.st_size),
            datetime.fromtimestamp(status.st_mtime).strftime('%Y-%m-%d %H:%M'),
            _TYPES[data['format']],
            str(len(_records(data))),
            style=None if path == defaults[data['format']] else 'dim',
        )
    byron_logging._console.print(table)
```
