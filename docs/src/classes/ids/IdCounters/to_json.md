# IdCounters.to_json

Method of `IdCounters`, defined in `src/byron/classes/ids.py`.

## Overview

Returns the counters of the persistent keys, `node`, `parameter` and `individual`, as JSON-able data: their ids end up in checkpoints, so a resumed run must not reuse them. The class ids and the automatic names are never saved, as each process rebuilds its classes. `byron.sys.state_to_json` saves this under `counters`.

## Pseudocode

```text
return {key: last(key) for key in PERSISTENT}                 # (1)
```

## Steps

1. Return the last id of each persistent key, 0 for those never used.
