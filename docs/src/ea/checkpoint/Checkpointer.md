# Checkpointer

| 🖌️ |  |
| --- | --- |
| **Source** | [`ea/checkpoint.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/ea/checkpoint.py) |
| **Code time** | 20-Dec-2026 22:14:25 |
| **Commit** | [`c160567`](https://github.com/cad-polito-it/byron/commit/c16056707b3cc6ab66f71409357f38ea57aa4431) *feat(ea)!: checkpoints always complete, old ones removed on start* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

The checkpoint of a run: a file saved at each generation by [`simple_ea`](../simple_ea/simple_ea.md). The name is a template filled with the symbols of `CHECKPOINT_SYMBOLS`, such as `{generation}`. When the name differs from the previous one, the previous file is deleted once the new one is saved; otherwise the file is replaced, so that a run keeps one checkpoint.

At the start of a run, `start` either loads the latest checkpoint to resume, or deletes the old checkpoints of the same name. A failure while saving is a warning, not an error: the run goes on. `Checkpointer(None, ...)` or `False` disables checkpoints. It raises [`ByronError`](../../user_messages/exception/ByronError.md) if the name is malformed or names an unknown symbol.

## \_\_init\_\_

Stores the template, after checking it. `True` stands for the global option `$checkpoint_file`; `None`, `False` or an empty name for no checkpoints. `ea` is the name of the EA, used in the messages.

### Pseudocode

```text
if checkpoint_file = True: checkpoint_file ← option $checkpoint_file       # [1]
template ← str(checkpoint_file) if truthy else None                        # [2]
if template ≠ None: _check_template(template)                              # [3]
ea ← ea; previous ← None                                                   # [4]
```

### Implementation

```python
def __init__(self, checkpoint_file: str | Path | bool | None, ea: str) -> None:
    # [step 1]
    if checkpoint_file is True:
        checkpoint_file = DEFAULT_OPTIONS.get('$checkpoint_file')
    # [step 2]
    # None, False and '' all mean no checkpoints
    self._template = str(checkpoint_file) if checkpoint_file else None
    # [step 3]
    if self._template is not None:
        _check_template(self._template)
    # [step 4]
    # the file saved last, to be deleted when the name changes
    self._ea = ea
    self._previous: Path | None = None
```

## \_existing

Lists the checkpoints on disk as `(generation, mtime, name)`, with generation -1 if the name has no `{generation}`. Without a template it lists nothing.

### Pseudocode

```text
if template = None: return []                                              # [1]
if no symbols: return [(-1, mtime, name)] if the file exists else []        # [2]
pattern, regex ← _patterns(template)                                       # [3]
for name ∈ glob(pattern): if regex fully matches name:                     # [4]
    generation ← digits of the group, or -1                                # [5]
    add (generation, mtime(name), name)                                    # [5]
return found                                                               # [6]
```

### Implementation

```python
def _existing(self) -> list[tuple[int, float, str]]:
    # [step 1]
    if self._template is None:
        return list()
    # [step 2]
    # a fixed name: doubled braces are literal braces, so format() unescapes
    # them
    if not _fields(self._template):
        path = Path(self._template.format())
        return [(-1, path.stat().st_mtime, str(path))] if path.exists() else list()
    # [step 3]
    # NOTE[CC]: match any symbol, not only {generation} (16-dec-2026)
    pattern, regex = _patterns(self._template)
    found = list()
    # [step 4]
    # the glob is loose, the regular expression is exact
    for name in glob.glob(pattern):
        if match := regex.fullmatch(name):
            # [step 5]
            # separators such as '1,000' are dropped
            digits = match.groupdict().get('generation')
            generation = int(re.sub(r'\D', '', digits)) if digits else -1
            found.append((generation, os.path.getmtime(name), name))
    # [step 6]
    return found
```

## latest

A property. Returns the latest checkpoint on disk, or `None`: the existing file with the highest generation, if the name has `{generation}`, and then the most recently modified.

### Pseudocode

```text
found ← _existing()                                  # [1]
return Path of max(found) if found, else None        # [2]
```

### Implementation

```python
@property
def latest(self) -> Path | None:
    # [step 1]
    found = self._existing()
    # [step 2]
    # tuples compare by generation, then mtime, then name
    return Path(max(found)[2]) if found else None
```

## start

Returns the population to start from. When resuming, it loads the latest checkpoint (or the given file) and remembers it as the previous one; otherwise it deletes the existing checkpoints of the name and returns the given population unchanged. It raises [`ByronError`](../../user_messages/exception/ByronError.md) if there is no checkpoint to resume, and, in paranoia mode, if both a population and `resume` are given.

### Pseudocode

```text
if resume:                                                                 # [1]
    assert population = None                                              # [1]
    filename ← latest if resume = True else Path(resume)                   # [2]
    if filename = None ∨ ¬exists(filename): fail "no checkpoint to resume" # [3]
    previous ← filename; log at info                                       # [4]
    population ← Population(top_frame); load_json(filename)                # [5]
    return population                                                      # [5]
for each existing checkpoint, oldest first: log and delete it              # [6]
return population                                                          # [7]
```

### Implementation

```python
def start(self, top_frame: type, population: Population | None, resume: bool | str | Path) -> Population | None:
    if resume:
        # [step 1]
        # paranoia only
        assert population is None, f"{PARANOIA_VALUE_ERROR}: Can't both resume and start from a population"
        # [step 2]
        # True means the latest; otherwise the file named by the user
        filename = self.latest if resume is True else Path(resume)
        # [step 3]
        if filename is None or not filename.exists():
            raise ByronError(
                f"{self._ea}: No checkpoint to resume: expected {filename or self._template}"
                + " — run without 'resume' to start over"
            )
        # [step 4]
        # it will be deleted when the first new checkpoint is saved
        self._previous = filename
        byron_logging.info("%s: Resuming from checkpoint %s", self._ea, filename)
        # [step 5]
        population = Population(top_frame)
        population.load_json(filename)
        return population
    # [step 6]
    # NOTE[CC]: a new run deletes the old checkpoints, instead of refusing
    # to start (20-dec-2026)
    for _, _, name in sorted(self._existing()):
        byron_logging.info("%s: Removing old checkpoint %s", self._ea, name)
        Path(name).unlink(missing_ok=True)
    # [step 7]
    return population
```

## save

Saves the checkpoint of this generation and deletes the previous one if its name differs. A failure is logged and reported with a runtime warning, and the run goes on.

### Pseudocode

```text
if template = None: return                                   # [1]
filename ← _numbered(template, population)                   # [2]
try: population.save_json(filename); log at debug            # [3]
on Exception: log error, runtime warning, return             # [4]
if previous ≠ None ∧ previous ≠ filename: delete previous    # [5]
previous ← filename                                          # [6]
```

### Implementation

```python
def save(self, population: Population) -> None:
    # [step 1]
    if self._template is None:
        return
    # [step 2]
    filename = _numbered(self._template, population)
    try:
        # [step 3]
        population.save_json(filename)
        byron_logging.debug("%s: Checkpoint saved to %s", self._ea, filename)
    except Exception as problem:
        # [step 4]
        # the old checkpoint is kept, since the new one failed
        byron_logging.error("%s: Failed to save checkpoint: %s", self._ea, problem)
        runtime_warning(f"{self._ea}: Failed to save checkpoint: {problem} — the run continues without it")
        return
    # [step 5]
    # a name without {generation} is overwritten, so nothing to delete
    if self._previous is not None and self._previous != filename:
        self._previous.unlink(missing_ok=True)
    # [step 6]
    self._previous = filename
```
