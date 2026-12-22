# OperatorPicker.to_json

Method of `OperatorPicker`, defined in `src/byron/ea/operator_picker.py`.

## Overview

Returns the state of the picker as JSON-able data, which `simple_ea` saves in `ea_state['operator_picker']` of each checkpoint, so that a resumed run picks like an uninterrupted one. The arms are keyed by the `__name__` of their operator (M8). The parameters of `__init__` are not saved: a resumed run gets them again from `operator_picker_init`.

## Pseudocode

```text
return {t, global, last (by name, or None), outage, flatten,                   # (1)
        arms: {name: {n, s, hist, pending, tries, streak, window,         # (2)
                      until, strike, seen}}}                             # (2)
```

## Steps

1. Save the clock of pulls, the global abort window, the name of the last pick (normally `None`, since `update` runs before the checkpoint) and the state of the outage guard, with the flattening of the working operators.
2. Save the state of each operator, with the snapshot of its statistics.
