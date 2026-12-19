> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Paranoid.run_paranoia_checks

Method of `Paranoid`, defined in `src/byron/classes/paranoid.py`.

## Overview

Checks the internal consistency of an object. The base implementation checks nothing and returns `True`; subclasses override it with their specific checks, call the parent implementation, and raise `AssertionError` on any inconsistency. It is meant to be called as `assert obj.run_paranoia_checks()`, so that the checks disappear with `python -O`.

## Pseudocode

```text
return True  # (1)
```

## Steps

1. Return `True`. Subclasses chain to it through `super().run_paranoia_checks()`.
