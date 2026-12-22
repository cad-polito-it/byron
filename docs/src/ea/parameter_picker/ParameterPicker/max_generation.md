# ParameterPicker.max_generation

Property of `ParameterPicker`, defined in `src/byron/ea/parameter_picker.py`.

## Overview

The number of generations after which `simple_ea` stops; `None` for no limit, 0 to stop right after the initialization (generation 0), 1 after the first generation, and so on (100 by default); a negative integer is an error in paranoia mode. It is a constant: `update` never changes it, and it is saved with the other values in `ea_state['parameter_picker']`. `simple_ea` takes it from the `max_generation` entry of its argument `parameters` or, if there is none, from its argument `max_generation`, which is a shorthand. The picker is read each time the stopping conditions are checked, and for the total of the progress bar.

## Pseudocode

```text
return values['max_generation']            # (1)
```

## Steps

1. Return the current value.
