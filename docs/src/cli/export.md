# export

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 27-Dec-2026 16:03:12 |
| **Commit** | [`7494224`](https://github.com/cad-polito-it/byron/commit/7494224b9b71c142c5263060da970ba593dcb94b) *feat(python): make Byron compatible with Python 3.13* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 16:03:12 |

## Overview

The actions `--export` and `--export-all` of both commands: saves the phenotype of an individual ([`_select`](_select.md)), or of all of them, one per file ([`_target`](_target.md), [`_program`](_program.md)). For a file of problems, `reason` says what to do with what is known of them ([`_reason_text`](_reason_text.md)): show it, the default; save it in another file, named as the program with `-reason.txt` or `-reason.json`; write it as comments at the top of the program; or nothing. No file is written if one of them exists, unless `force` is true.

## Pseudocode

```text
records ← all the individuals of the file, or the one selected
for each record:
    fail if it has no phenotype
    program ← its phenotype; target ← its file
    if it has problems: add comments to the program, a message, or another file, by reason
fail if two files are the same, or exist and not force
write the files; show the messages
```

## Implementation

```python
def export(
    file: Path | None = None,
    format_: str = POPULATION_FORMAT,
    number: str | None = None,
    output: str | None = None,
    output_dir: Path = Path('.'),
    force: bool = False,
    reason: str | None = None,
) -> None:
    path, data = _load(file, format_)
    records = _records(data)
    if number is not None:
        records = [_select(path, records, number)]
    texts: dict[Path, str] = dict()
    targets, messages = list(), list()
    for record in records:
        individual = record.individual
        if 'phenotype' not in individual:
            _fail(
                f"No phenotypes in {path}: expected a complete checkpoint"
                + " — load it and save it again with 'byron.ea.save_checkpoint'"
            )
        program = _program(data, individual)
        target = _target(output, output_dir, individual, _extension(data, individual))
        targets.append(target)
        if record.problems and reason != 'none':
            if reason == 'embed':
                symbol = _comment(data, individual['phenotype'])
                comments = [f'{symbol} {line}'.rstrip() for line in _reason_text(record).plain.splitlines()]
                program = '\n'.join([*comments, program])
            elif reason is None:
                messages.append(_reason_text(record))
            else:
                targets.append(target.with_name(f'{target.stem}-reason.{reason}'))
                texts[targets[-1]] = (
                    _reason_text(record).plain
                    if reason == 'txt'
                    else json.dumps({'id': individual['id'], 'problems': record.problems}, ensure_ascii=False, indent=1)
                )
        texts[target] = program
    _check_targets(targets, force)
    for target, text in texts.items():
        _write(target, text)
    for message in messages:
        byron_logging._console.print(message, highlight=False, soft_wrap=True)
    if len(records) == 1:
        byron_logging.info("Saved individual i%d of %s to %s", records[0].individual['id'], path, targets[0])
    else:
        byron_logging.info("Saved %d individuals of %s to %s", len(records), path, output_dir)
```
