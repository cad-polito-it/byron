# Profiles

A profile presets, for a particular use of Byron, the level of its log, the friendly hints about likely mistakes in the grammar, and the width of the output in a notebook. Choose one with the import that gives you the package:

```python
import byron  # let Byron guess
from byron.auto import byron  # let Byron guess (explicitly)
from byron.debug import byron  # still hacking the grammar/evaluator
from byron.notebook import byron  # playing in a Jupyter notebook
from byron.production import byron  # real runs with 'python -O'
```

| Profile | Log level | Friendly hints | Warns if |
|---|---|---|---|
| `debug` | INFO | all of them, once per location | Python runs with `-O` or `-OO`, or in a notebook |
| `notebook` | INFO | each one once, whatever location | Python runs with `-O` or `-OO`, or not in a notebook |
| `production` | WARNING | none | Python runs without `-O` or `-OO` |

The `notebook` profile also sets the width of the output to 160 columns, unless the environment variable `JUPYTER_COLUMNS` or `COLUMNS` sets it.

The `notebook` and `debug` profiles also report the optional packages that are missing (eg. `matplotlib`, `joblib`, `psutil`) and the features they would enable.

`auto` makes an educated guess: It picks `notebook` in a notebook, `production` with `-O` or `-OO`, and `debug` otherwise. A plain `import byron` applies the same profile as `from byron.auto import byron`.

Only a bare `import byron` also shows the welcome ([`byron.welcome()`](src/__init__/welcome.md)): the version, the mode, the host and the environment. Any other import, such as `from byron.auto import byron`, `from byron import logging` or `import byron.operators`, does not. In a script, the welcome is printed on standard error, with `-O` too.

[`byron.current_profile()`](src/profiles/current_profile.md) tells which profile is in use, eg. `'debug (auto)'`.

## Profiles and `-O`

The [paranoia checks](https://cad-polito-it.github.io/byron/paranoia) and the friendly hints are in `assert` statements, so only the interpreter can turn them on or off: A profile can, at most, hide the hints. This is why `notebook` and `debug` warn under `-O`, which removes the checks and the hints that these profiles are meant to show, and why `production` warns without `-O`, since the checks then stay on and slow down the evolution:

```sh
$ python -O ./super-fuzzer.py     # with 'from byron.production import byron'
```

When the checks are on and you did not choose a profile, ie. with a plain `import byron` or with `from byron.auto import byron`, Byron warns once, at the import, that the checks impair performance.

## Details

The log level is that of the logger `'byron'`; [`byron.logging.set_level`](src/logging/set_level.md) changes it at any time.

If the log has already been initialized, Byron uses the log level that your application has set, and its messages go to your handlers. A friendly warning says so at the import, except with the `production` profile or `-O`; [`byron.setup_logger()`](src/logging/setup_logger.md) switches to Byron's console.

The friendly hints are [`ByronFriendlyWarning`](src/user_messages/messaging/ByronFriendlyWarning.md)s, filtered with `warnings.filterwarnings`, unless Python was started with `-W` options, which then decide.

The functions are described in the [notes of `byron.profiles`](https://cad-polito-it.github.io/byron/src/profiles/).

