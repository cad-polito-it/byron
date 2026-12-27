# _action

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 27-Dec-2026 16:03:12 |
| **Commit** | [`7494224`](https://github.com/cad-polito-it/byron/commit/7494224b9b71c142c5263060da970ba593dcb94b) *feat(python): make Byron compatible with Python 3.13* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 16:03:12 |

## Overview

Returns the action asked for with a flag, or `None`. `actions` maps each action to the parameters that go with it: two actions, or a parameter given that does not go with the action, are an error. Used by [`checkpoint`](checkpoint.md) and [`problems`](problems.md).

## Pseudocode

```text
given ← parameters written in the command line
chosen ← those that are actions; if two: fail
action ← the one chosen, or None
if a parameter given does not go with the action: fail
return action
```

## Implementation

```python
def _action(ctx: typer.Context, actions: dict[str, tuple[str, ...]]) -> str | None:
    # NOTE[GX]: the actions are flags, not commands; none is a choice too
    # (27-dec-2026)
    # (the name of the source, as Typer may come with its own copy of Click)
    given = {
        p.name: max((*p.opts, *p.secondary_opts), key=len)
        for p in ctx.command.params
        if (source := ctx.get_parameter_source(p.name)) is not None and source.name == 'COMMANDLINE'
    }
    chosen = [name for name in given if name.startswith('do_')]
    if len(chosen) > 1:
        _fail(f"Both '{given[chosen[0]]}' and '{given[chosen[1]]}' given: expected at most one action")
    action = chosen[0].removeprefix('do_') if chosen else None
    for name, option in given.items():
        if name not in chosen and (action is None or name not in actions[action]):
            others = ', '.join(f"'--{a.replace('_', '-')}'" for a, names in actions.items() if name in names)
            what = f"does not go with '{given[chosen[0]]}'" if chosen else "needs an action"
            _fail(f"Option '{option}' {what}: expected it with {others}")
    return action
```
