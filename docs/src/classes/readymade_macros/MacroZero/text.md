> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# MacroZero.text

Property of `MacroZero`, defined in `src/byron/classes/readymade_macros.py`.

## Overview

The text of the header of the phenotype, with the date and the time of the dump: `"{_comment} Automagically written by Byron v<version> on <date> at <time>"`, where `{_comment}` is still to be formatted by `Macro.dump`. Before 17-Dec-2026 the time was that of the import of the module, frozen in `TEXT` (known bug L16). A fitness function that reads the header, e.g. counting characters of the whole dump, now sees a different header at each second: use `strip_phenotypes=True`, or ignore the first line.

## Pseudocode

```text
now ← datetime.today()                                             # (1)
return TEXT + ' on ' + now as DD-Mon-YYYY + ' at ' + now as HH:MM:SS  # (2)
```

## Steps

1. Read the current date and time.
2. Append them to `TEXT`, which holds the comment placeholder, the words and the version of Byron.
