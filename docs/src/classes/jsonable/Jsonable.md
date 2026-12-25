# Jsonable

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/jsonable.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/jsonable.py) |
| **Code time** | 17-Dec-2026 19:54:59 |
| **Commit** | [`6a2f294`](https://github.com/cad-polito-it/byron/commit/6a2f29454219c2bb6341560d87148849f2bcde81) *feat!: add frame_parameter, one counter for all the ids, fix H1-H4 and more* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

An object whose state can be marshaled into JSON-able data (dicts, lists, strings, numbers, booleans and `None`). `to_json` stores the internal parameters of the object, then calls the `to_json` of the objects it holds, by composition; `from_json` unmarshals that data into a freshly created object. An override replaces the inherited methods completely, without calling `super()`. Here both raise `NotImplementedError`. It is a plain class rather than an `ABC`, since the syntactic elements already have their own metaclass ([`SElementMeta`](../selement/SElementMeta.md)), and it has no `__slots__` of its own.

`save_json` and `load_json` work on any `Jsonable`, through its own `to_json` and `from_json`, and wrap the low-level `save_status` and `load_status`, the only functions that know the file format: JSON, compressed with gzip when the name of the file ends with `.gz`. To use another format, override `save_status`, `load_status` and `DEFAULT_FILENAME` in a subclass or in `Jsonable` itself. [`Population`](../population/Population.md), [`Individual`](../individual/Individual.md), [`Randy`](../../randy/main/Randy.md), [`Statistics`](../../registry/Statistics.md), [`IdCounters`](../ids/IdCounters.md) and the pickers derive from it.

## to\_json

Marshals the state of the object into JSON-able data; the base class raises `NotImplementedError` with the name of the class.

```python
def to_json(self) -> Any:
    raise NotImplementedError(f"{type(self).__qualname__} does not define 'to_json'")
```

## from\_json

Unmarshals the data of `to_json` into the object; the base class raises `NotImplementedError` with the name of the class.

```python
def from_json(self, data: Any) -> None:
    raise NotImplementedError(f"{type(self).__qualname__} does not define 'from_json'")
```

## save\_json

Saves the data of `to_json` to a file (`DEFAULT_FILENAME`, `byron-status.json`, if none), with `save_status`. A `NotImplementedError` from this object, or one it holds, is raised again with the name of the class and of the file.

### Pseudocode

```text
filepath ← DEFAULT_FILENAME if None                         # [1]
try: data ← to_json()                                       # [2]
on NotImplementedError: raise it with the class and the file   # [3]
save_status(filepath, data)                                 # [4]
```

### Implementation

```python
def save_json(self, filepath: str | Path | None = None) -> None:
    # [step 1]
    filepath = self.DEFAULT_FILENAME if filepath is None else filepath
    try:
        # [step 2]
        data = self.to_json()
    except NotImplementedError as problem:
        # [step 3]
        # NOTE[GX]: trap, then propagate with the context (13-dec-2026)
        raise NotImplementedError(f"Can't save {type(self).__qualname__} to {filepath}: {problem}") from problem
    # [step 4]
    self.save_status(filepath, data)
```

## load\_json

Restores the state saved by `save_json`, with `load_status` and `from_json`; the error of a missing `from_json` is raised again with the context, as in `save_json`.

### Pseudocode

```text
filepath ← DEFAULT_FILENAME if None                         # [1]
data ← load_status(filepath)                                # [2]
try: from_json(data); on NotImplementedError: raise it with the class and the file   # [3]
```

### Implementation

```python
def load_json(self, filepath: str | Path | None = None) -> None:
    # [step 1]
    filepath = self.DEFAULT_FILENAME if filepath is None else filepath
    # [step 2]
    data = self.load_status(filepath)
    # [step 3]
    try:
        self.from_json(data)
    except NotImplementedError as problem:
        raise NotImplementedError(f"Can't load {type(self).__qualname__} from {filepath}: {problem}") from problem
```

## save\_status

A class method: writes JSON-able data to a JSON file, compressed with gzip if the name ends with `.gz`. The data goes to a temporary file first, renamed only when complete, so a failure never leaves a truncated file, nor replaces a good one; the folder is created if needed. Override it, with `load_status`, to change the format.

### Pseudocode

```text
filepath ← Path(filepath); create its parent folder                         # [1]
temporary ← filepath + '.tmp'                                               # [2]
try: write the JSON to temporary; os.replace(temporary, filepath)           # [3]
finally: delete temporary if it is still there                              # [4]
```

### Implementation

```python
@classmethod
def save_status(cls, filepath: str | Path, data: Any) -> None:
    # [step 1]
    filepath = Path(filepath)
    filepath.parent.mkdir(parents=True, exist_ok=True)
    # [step 2]
    temporary = filepath.with_name(filepath.name + '.tmp')
    try:
        # [step 3]
        # os.replace is atomic on the same filesystem
        with _open(temporary, 'w', compressed=_is_compressed(filepath)) as file:
            json.dump(data, file, ensure_ascii=False, indent=1)
        os.replace(temporary, filepath)
    finally:
        # [step 4]
        temporary.unlink(missing_ok=True)
```

## load\_status

A class method: reads the data written by `save_status`, from a file compressed with gzip if its name ends with `.gz`.

```python
@classmethod
def load_status(cls, filepath: str | Path) -> Any:
    filepath = Path(filepath)
    with _open(filepath, 'r', compressed=_is_compressed(filepath)) as file:
        return json.load(file)
```
