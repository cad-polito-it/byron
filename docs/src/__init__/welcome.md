# welcome

| 🖌️ |  |
| --- | --- |
| **Source** | [`__init__.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/__init__.py) |
| **Code time** | 22-Dec-2026 15:17:33 |
| **Commit** | [`f79aede`](https://github.com/cad-polito-it/byron/commit/f79aedeabbc4ad7f367037f66e45efd0fe9ec698) *feat(sys)!: rename log_operators to operators_log and polish reports* |
| **Doc time** | 24-Dec-2026 13:20:07 |

## Overview

Shows the welcome of Byron: the version, the codename, the date, the copyright, the mode ([`_settings_description`](_settings_description.md)), the host and the environment ([`_machine_description`](_machine_description.md)). The labels of the mode, the host and the environment are dimmed, and the values aligned. It is printed, not logged: no level hides it, and the handlers of the application do not receive it. In a notebook it displays an HTML block with the portrait of Lord Byron; otherwise, or if `file` is given, it prints the five lines on `file`, `sys.stderr` by default, with colors only on a terminal. A bare `import byron` calls it ([`_is_bare_import`](_is_bare_import.md)); any other import does not, nor does a child process or pytest.

## Pseudocode

```text
v, d ← split the version at the last '.'                                   # [1]
copyright ← __copyright__ with '©' for '(c)'; details ← _settings_description(), then _machine_description()                         # [2]
text ← the version, the copyright and the details, labels dimmed           # [3]
if notebook_mode ∧ file = None: display an HTML block with the portrait    # [4]
else: flush stdout; print the text on file, or sys.stderr                  # [5]
```

## Implementation

```python
def welcome(*, file: TextIO | None = None) -> None:
    # [step 1]
    import re

    # 0.8a2.dev0 → v = 0.8a2, d = dev0
    v, d = __version__.rsplit(".", maxsplit=1)
    # [step 2]
    # the symbol © in the text shown; __copyright__ keeps (c)
    copyright_ = __copyright__.replace('(c)', '©')
    from rich.markup import escape as escape_markup

    details = [_settings_description(), *_machine_description()]
    labels = re.compile('^(Mode:|Host:|Env:)')
    # [step 3]
    __welcome__ = "\n".join(
        [
            f'[bold]This is Byron v{v} [italic]"{__codename__}"[/italic] ({d} @ {__date__})[/]',
            f"[bold]{copyright_}[/]",
            *(labels.sub(r'[dim]\1[/]', escape_markup(line)) for line in details),
        ]
    )

    if notebook_mode and file is None:
        # [step 4]
        # NOTE[GX]: show the portrait of Lord Byron beside the text, as HTML
        # (20-dec-2026)
        from html import escape

        from IPython.display import HTML, display

        from byron._portrait import PORTRAIT_PNG_BASE64

        text = ...  # the same five lines, HTML-escaped
        display(HTML(...))  # a flex row: the portrait (64 px) and the text
    else:
        # [step 5]
        from sys import stderr, stdout

        from rich.console import Console

        stdout.flush()  # keeps the order with what was printed before
        console = Console(file=file or stderr, force_jupyter=False, highlight=False, soft_wrap=True)
        console.print(__welcome__)
```
