# welcome

Function, defined in `src/byron/__init__.py`.

## Overview

Shows the welcome banner of Byron: version, code name, date, copyright and, on a third line (since 22-Dec-2026), the machine it runs on (`_machine_description`). In a notebook it displays, as HTML, the portrait of Lord Byron embedded in `src/byron/_portrait.py` with the three lines to their right (since 20-Dec-2026); elsewhere it logs each line at the given level, a number or a name (INFO by default), passed to `byron.logging.log` and returns `True`. The call at import time is commented out.

## Pseudocode

```text
(v, d) ← __version__ split at its last '.'                                       # (1)
W ← 'This is Byron v' + v + ' "' + __codename__ + '" (' + d + ' @ ' + __date__ + ')\n' + __copyright__
      + '\n' + _machine_description()                                                # (1)
if notebook_mode: display HTML(portrait | W, bold and italic)                     # (2)
else:                                                                             # (3)
    flush stderr and stdout                                                       # (3)
    for line in W: byron.logging.log(level, line)                                 # (3)
    flush stderr and stdout;  return True                                         # (3)
```

## Steps

1. Split the version into its main part and its last component, and build the three-line banner with `rich` markup, the last line dimmed and escaped.
2. In a notebook, display one HTML block: the portrait, a base64 PNG from `PORTRAIT_PNG_BASE64` as a data URI, 64 pixels high, and to its right the same three lines, in monospace, with HTML tags in place of the `rich` markup and the values escaped. Return `None`.
3. Elsewhere, flush the standard streams, log each line, flush again, and return `True`.
