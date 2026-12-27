# export_image

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 27-Dec-2026 16:03:12 |
| **Commit** | [`7494224`](https://github.com/cad-polito-it/byron/commit/7494224b9b71c142c5263060da970ba593dcb94b) *feat(python): make Byron compatible with Python 3.13* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 16:03:12 |

## Overview

The actions `--export-lgp` and `--export-forest` of both commands: saves the image of an individual ([`_draw`](_draw.md)), by default in `individual-%d-lgp.png` or `individual-%d-forest.png`; the extension sets the format. Fails without Matplotlib, or if the file holds no genotype for the individual.

## Implementation

```python
def export_image(
    kind: str,
    number: str,
    file: Path | None = None,
    format_: str = POPULATION_FORMAT,
    output: str | None = None,
    output_dir: Path = Path('.'),
    force: bool = False,
) -> None:
    if not matplotlib_available:
        _fail("Images need matplotlib: expected it installed — pip install 'byron[all]'")
    path, data = _load(file, format_)
    individual = _select(path, _records(data), number).individual
    if 'nodes' not in individual or data.get('grammar') is None:
        _fail(f"No genotype for individual i{individual['id']} in {path}: expected one — export its phenotype")
    target = _target(output, output_dir, individual, '.png', f'-{kind}')
    _check_targets([target], force)
    _draw(kind, data, individual, _canonic_ids(individual), target)
    byron_logging.info("Saved the image of individual i%d of %s to %s", individual['id'], path, target)
```
