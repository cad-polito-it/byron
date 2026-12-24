# _files

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 20-Dec-2026 23:57:50 |
| **Commit** | [`d4a1383`](https://github.com/cad-polito-it/byron/commit/d4a13833d97a77b587bd03c1beca39881e57b571) *feat(cli)!: export sources, forests or LGP figures with -f, normalizing ids* |
| **Doc time** | 24-Dec-2026 14:00:13 |

## Overview

Returns the file of each selected individual, as `(file, rank, individual, fitness)`. `name` is the whole name, a template of `rank`, `id` and `generation`, and sets the type to `''`; otherwise the name is `stem` with the type, or `default_type`, as extension (`go` and `.go` alike; an empty type gives no extension). It fails on a malformed name, and if a file exists and `force` is false; it logs a warning if both `name` and `type_` are given. Used by [`export`](export.md).

## Pseudocode

```text
if name ≠ None ∧ type_ ≠ None: warn that the type is ignored                         # [1]
if name = None: name ← stem + '.' + extension (type or default type, no leading '.'; only stem if it is empty)  # [2]
for rank, individual, fitness ∈ selected:                                            # [3]
    filename ← name.format(rank, id, generation); on error: fail "malformed name"    # [3]
    files += (directory / filename, ...)                                             # [4]
if some file exists ∧ ¬force: fail                                                   # [5]
return files                                                                         # [6]
```

## Implementation

{% raw %}
```python
def _files(directory, data, selected, name, type_, *, stem, default_type, force):
    # [step 1]
    # NOTE[CC]: '--name' is the whole name, and sets the type to ''
    # (20-dec-2026)
    if name is not None and type_ is not None:
        byron_logging.warning("Both '--name' and '--type' given: the type %r is ignored — put it in the name", type_)
    # [step 2]
    # 'go' and '.go' alike; an empty type gives no extension
    if name is None:
        extension = (default_type if type_ is None else type_).lstrip('.')
        name = stem + (f'.{extension}' if extension else '')
    files = list()
    # [step 3]
    for rank, individual, fitness in selected:
        try:
            filename = name.format(rank=rank, id=individual['id'], generation=data['generation'])
        except (KeyError, IndexError, ValueError) as problem:
            _fail(f"Malformed name {name!r}: {problem} — use {{rank}}, {{id}} and {{generation}}")
            raise  # never reached, _fail leaves
        # [step 4]
        files.append((directory / filename, rank, individual, fitness))
    # [step 5]
    existing = [str(f) for f, *_ in files if f.exists()]
    if existing and not force:
        _fail(f"Files already exist, e.g. {existing[0]}: expected new files — pass '--force' to overwrite them")
    # [step 6]
    return files
```
{% endraw %}
