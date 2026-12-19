> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Profiles

A profile presets how verbose Byron is for a use: the level of its log, the friendly hints about likely mistakes in the grammar, and the width of the output in a notebook. Choose one with the import that gives you the package:

```python
from byron.notebook import byron    # in a Jupyter notebook
from byron.debug import byron       # while writing the grammar and the evaluator
from byron.production import byron  # for real runs, with 'python -O'
```

| Profile | Log level | Friendly hints | Warns if |
|---|---|---|---|
| `notebook` | INFO | each one once | Python runs with `-O` or `-OO`, or not in a notebook |
| `debug` | INFO | all of them, once per location | Python runs with `-O` or `-OO` |
| `production` | WARNING | none | Python runs without `-O` or `-OO` |

The `notebook` profile also sets the width of the output to 160 columns, unless the variable `JUPYTER_COLUMNS` or `COLUMNS` sets it.

The `notebook` and `debug` profiles also report the optional packages that are missing (`matplotlib`, `joblib`, `psutil`) and the features they would enable; `production` does not.

A plain `import byron` is the same as `from byron.auto import byron`: it picks `notebook` in a notebook, `production` with `-O` or `-OO`, and `debug` otherwise. It never warns, and it keeps a log level that your application has already set. `byron.current_profile()` tells which profile is in use, e.g., `'debug (auto)'`.

## Profiles and `-O`

The [paranoia checks](https://cad-polito-it.github.io/byron/paranoia) and the friendly hints are `assert` statements, so only the interpreter can turn them on or off: a profile cannot. This is why `notebook` and `debug` warn under `-O`, which removes the checks and the hints they are meant to show, and `production` warns without `-O`, which leaves the checks on and slows down the evolution:

```sh
$ python -O ./super-fuzzer.py     # with 'from byron.production import byron'
```

When the checks are on and you did not choose a profile, i.e., with a plain `import byron` or with `from byron.auto import byron`, Byron warns once, at the import, that they impair the performance.

## Details

The log level is that of the logger `'byron'`; `byron.logging.set_level` changes it at any time. The friendly hints are `ByronFriendlyWarning`s, filtered with `warnings.filterwarnings`, unless Python was started with `-W` options, which then decide. The functions are described in the [notes of `byron.profiles`](https://cad-polito-it.github.io/byron/src/profiles/).
