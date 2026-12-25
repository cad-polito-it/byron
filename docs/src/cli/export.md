# export

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 20-Dec-2026 23:57:50 |
| **Commit** | [`d4a1383`](https://github.com/cad-polito-it/byron/commit/d4a13833d97a77b587bd03c1beca39881e57b571) *feat(cli)!: export sources, forests or LGP figures with -f, normalizing ids (plus uncommitted changes)* |
| **Doc time** | 24-Dec-2026 13:20:07 |

## Overview

The command `byron export`: saves the individuals of a checkpoint, one per file, best first. With `-f src`, the default, the phenotypes, named `individual_{rank:03d}_{id}` with the type as extension; with `-f forest` or `-f lgp`, the images of the individuals, as `as_forest` and `as_lgp` draw them (they need matplotlib), named `individual_{rank:03d}_{id}_forest.png` or `…_lgp.png`. An `index.csv` in the directory lists the files, with the rank, the id, the fitness, the birth, the age and the operator of each individual. With `--normalize`, the default, the nodes are numbered in the order of the phenotype. `--best N` or `--id ID` select the individuals; `--name` is the whole name of each file; `--type` the extension; `--zoom` scales the images; `--force` overwrites existing files. It fails on conflicting options, existing files without `--force`, a missing matplotlib, or a checkpoint without phenotypes.

## Pseudocode

```text
path, data ← _load(checkpoint); selected ← _select(path, data, best, ids)                 # [1]
stem, default_type ← by format: individual_{rank:03d}_{id}, txt, or the same + _format, png   # [2]
files ← _files(directory, data, selected, name, type_, ...)                              # [3]
if src: phenotypes ← _phenotypes; elif no matplotlib: fail                               # [4]
create the directory                                                                     # [5]
for each file, with a progress bar:                                                      # [6]
    renumber ← canonic ids, or the saved ones if ¬normalize                              # [6]
    src: write the phenotype (renamed if normalize); images: _draw                       # [7]
write index.csv                                                                          # [8]
log the summary                                                                          # [9]
```

## Implementation

{% raw %}
```python
@app.command('export')
def export(
    checkpoint=None,
    directory=Path('.'),
    format_='src',
    best=None,
    ids=None,
    normalize=True,
    name=None,
    type_=None,
    zoom=1.0,
    force=False,
) -> None:
    # [step 1]
    path, data = _load(checkpoint)
    selected = _select(path, data, best, ids)
    # [step 2]
    if format_ == 'src':
        stem, default_type = 'individual_{rank:03d}_{id}', 'txt'
    else:
        stem, default_type = f'individual_{{rank:03d}}_{{id}}_{format_}', 'png'
    # [step 3]
    files = _files(directory, data, selected, name, type_, stem=stem, default_type=default_type, force=force)
    # [step 4]
    if format_ == 'src':
        phenotypes = _phenotypes(path, data)
    elif not matplotlib_available:
        _fail("Images need matplotlib: expected it installed — pip install 'byron[all]'")

    # [step 5]
    # NOTE[GX]: one command for the phenotypes and the images, with the nodes
    # numbered as in the canonic form by default (20-dec-2026)
    directory.mkdir(parents=True, exist_ok=True)
    # [step 6]
    with byron_logging.start_progress(f"Exporting ({format_})", total=len(files)):
        for count, (file, _, individual, _) in enumerate(files, start=1):
            renumber = _canonic_ids(individual) if normalize else {n['id']: n['id'] for n in individual['nodes']}
            # [step 7]
            if format_ == 'src':
                text = phenotypes[individual['id']]
                # NOTE[GX]: UTF-8 whatever the locale (25-dec-2026)
                file.write_text(_renamed(text, renumber) if normalize else text, encoding='utf-8')
            else:
                _draw(format_, data, individual, renumber, file, zoom)
            byron_logging.progress(completed=count)
    # [step 8]
    # NOTE[GX]: UTF-8 whatever the locale (25-dec-2026)
    with open(directory / 'index.csv', 'w', encoding='utf-8', newline='') as index:
        writer = csv.writer(index)
        writer.writerow(['file', 'rank', 'id', 'fitness', 'birth', 'age', 'operator'])
        for file, rank, individual, fitness in files:
            age = individual.get('age', dict())
            operator = individual.get('lineage', dict()).get('operator') or ''
            writer.writerow(
                [file.name, rank, individual['id'], fitness, age.get('birth'), age.get('apparent_age'), operator]
            )
    # [step 9]
    byron_logging.info(
        "Saved %d individuals of %s (generation %s, %s) to %s", len(files), path, data['generation'], format_, directory
    )
```
{% endraw %}
