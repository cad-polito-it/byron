# _reason_text

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 27-Dec-2026 16:03:12 |
| **Commit** | [`7494224`](https://github.com/cad-polito-it/byron/commit/7494224b9b71c142c5263060da970ba593dcb94b) *feat(python): make Byron compatible with Python 3.13* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 16:03:12 |

## Overview

Returns all that is known of the problems of an individual, as a Rich `Text`, whose styles are used on the screen only: the kind, the reason, the occurrences, if more than one, the generation, the evaluator, the command, its return code, the time, and the standard output, standard error and traceback. Used by [`export`](export.md).

## Implementation

```python
def _reason_text(record: _Record) -> Text:
    # NOTE[GX]: some color, red for the kind only (27-dec-2026)
    text = Text.assemble((f"Individual i{record.individual['id']}\n", 'bold'))
    for problem in record.problems:
        fields = [("Problem", problem['kind'], 'bold red')]
        for key, label in (
            ('reason', "Reason"),
            ('generation', "Generation"),
            ('evaluator', "Evaluator"),
            ('command', "Command"),
        ):
            if problem.get(key) is not None:
                fields.append((label, str(problem[key]), ''))
        if problem.get('count', 1) > 1:
            # the same program had the same problem again
            fields.append(("Occurrences", str(problem['count']), ''))
        if 'returncode' in problem:
            code = problem['returncode']
            fields.append(("Return code", "none, timed out" if code is None else str(code), ''))
        if problem.get('seconds') is not None:
            fields.append(("Time", _format_seconds(problem['seconds']), ''))
        for label, value, style in fields:
            text.append(f"{label}: ", 'cyan').append(f'{value}\n', style)
        for key in ('stdout', 'stderr', 'traceback'):
            if problem.get(key):
                text.append(f"--- {key} ---\n", 'dim')
                text.append(problem[key].rstrip('\n') + '\n')
        text.append("---\n", 'dim')
    return text
```
