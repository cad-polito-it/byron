# welcome

| 🖌️ |  |
| --- | --- |
| **Source** | [`__init__.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/__init__.py) |
| **Code time** | 22-Dec-2026 15:17:33 |
| **Commit** | [`f79aede`](https://github.com/cad-polito-it/byron/commit/f79aedeabbc4ad7f367037f66e45efd0fe9ec698) *feat(sys)!: rename log_operators to operators_log and polish reports* |
| **Doc time** | 24-Dec-2026 13:20:07 |

## Overview

Shows the welcome of Byron: the version, the codename, the date, the copyright and the machine description ([`_machine_description`](_machine_description.md)). In a notebook it displays an HTML block with the portrait of Lord Byron and returns `None`; otherwise it logs the three lines at `level` and returns `True`. It is called by the profiles that show a welcome, not by a plain `import byron`.

## Pseudocode

```text
v, d ← split the version at the last '.'                                   # [1]
copyright ← __copyright__ with '©' for '(c)'; machine ← _machine_description()   # [2]
text ← three lines with the version, the copyright and the machine         # [3]
if notebook_mode: display an HTML block with the portrait; return None     # [4]
flush stderr and stdout; log each line at `level`; flush; return True      # [5]
```

## Implementation

```python
def welcome(level: int | str = logging.INFO) -> bool | None:  # (None: notebook mode returns nothing)
    # [step 1]
    # 0.8a2.dev0 → v = 0.8a2, d = dev0
    v, d = __version__.rsplit(".", maxsplit=1)
    # [step 2]
    # the symbol © in the text shown; __copyright__ keeps (c)
    copyright_ = __copyright__.replace('(c)', '©')
    from rich.markup import escape as escape_markup

    machine = _machine_description()
    # [step 3]
    __welcome__ = (
        f'[bold]This is Byron v{v} "[italic]{__codename__}[/italic]" ({d} @ {__date__})[/]\n'
        + f"[bold]{copyright_}[/]\n"
        + f'[dim]{escape_markup(machine)}[/]'
    )

    if notebook_mode:
        # [step 4]
        # NOTE[CC]: show the portrait of Lord Byron beside the text, as HTML
        # (20-dec-2026)
        from html import escape

        from IPython.display import HTML, display

        from byron._portrait import PORTRAIT_PNG_BASE64

        text = ...  # the same three lines, HTML-escaped
        display(HTML(...))  # a flex row: the portrait (64 px) and the text
    else:
        # [step 5]
        # the flushes keep the lines in order with other output
        from sys import stderr, stdout

        stderr.flush()
        stdout.flush()
        lines = __welcome__.split("\n")
        for m in lines:
            logging.log(level, "%s", m)
        stderr.flush()
        stdout.flush()
        return True
```
