# ProblemLog

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/problems.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/problems.py) |
| **Code time** | 27-Dec-2026 14:47:20 |
| **Commit** | not committed yet |
| **Doc time** | 27-Dec-2026 14:47:20 |

## Overview

The individuals that caused problems when evaluated, and the slowest ones, saved in a JSON file, compressed if its name ends with `.gz`. The evaluators fill it, when it is given with the option `problems` ([`EvaluatorABC`](../evaluator/EvaluatorABC.md)); `byron problems` reads the file. The user page is [problems](../../../problems.md).

A problem is saved with its kind, the reason, the outcome of the command or the traceback, and its individuals, each with the genotype and the phenotype. The nodes of a genotype are numbered as in the description of the grammar, saved in the file as in a checkpoint. Logging draws no random numbers and creates no ids, so a run is the same with and without it.

Of the individuals evaluated, only the `slowest` ones seen so far are kept, in a heap: a faster one cannot be among the slowest at the end.

## `__init__`

Checks and stores the options, and creates the empty log. The path is made absolute, as the program may change its directory.

### Implementation

```python
def __init__(
    self,
    filename: str | Path | None = None,
    *,
    slowest: int = 0,
    stderr: bool = False,
    check: Callable[[str, FitnessABC, DebugInfo | None], str | None] | None = None,
    max_per_kind: int | None = 100,
) -> None:
    assert check_value_range(slowest, 0)
    assert max_per_kind is None or check_value_range(max_per_kind, 1)
    # absolute, as the program may change its directory
    self._path = Path(self.DEFAULT_FILENAME if filename is None else filename).absolute()
    self._is_path_free = False  # not checked yet, see path
    self.slowest = slowest
    self.stderr = stderr
    self.check = check
    self.max_per_kind = max_per_kind
    self.entries: list[dict] = list()
    self.counts: dict[str, int] = dict()
    # NOTE[GX]: for the comments that `byron problems` writes in the
    # exported programs (27-dec-2026)
    self.comment: str | None = None
    self._index: dict[tuple, dict] = dict()  # to find the duplicates
    self._recorded: dict[str, int] = dict()  # as counts, only the entries
    self._times: list[float] = list()
    self._heap: list[tuple[float, int, dict]] = list()  # the slowest
    self._top_frame: type[FrameABC] | None = None  # of the first individual
    self._has_news = False
```

## `path`

Property: the file. The first time, it is chosen so that it does not exist yet, adding a number to the name if needed; afterwards it is always the same.

### Implementation

```python
@property
def path(self) -> Path:
    if not self._is_path_free:
        wanted, number = self._path, 0
        suffix = re.search(r'(\.[^.]+)?(\.gz)?$', wanted.name)
        suffix = suffix[0] if suffix else ''
        stem = wanted.name.removesuffix(suffix)
        while self._path.exists():
            number += 1
            self._path = wanted.with_name(f'{stem}-{number}{suffix}')
        if number:
            byron_logging.info("%s: %s already exists, saving to %s", self, wanted.name, self._path)
        self._is_path_free = True
    return self._path
```

## `_describe`

Returns the data saved for an individual: that of `Individual.to_json`, the phenotype and the name of its file. The genotype is left out if it cannot be serialized, or if the grammar is not that of the first individual recorded.

### Implementation

```python
def _describe(self, individual: Individual, phenotype: str, filename: str) -> dict:
    if self._top_frame is None:
        self._top_frame = individual.top_frame
    data = {'id': individual.id}
    # the nodes are described by the grammar, and the file holds only one
    if individual.top_frame is self._top_frame:
        try:
            data = individual.to_json()
        except SerializationError as problem:
            byron_logging.debug("%s: no genotype for %s: %s", self, individual, problem)
    return data | {'phenotype': phenotype, 'file': filename}
```

## `record`

Records a problem. The same phenotypes with the same kind are a duplicate, whatever the time in the header, and only increase its `count`; beyond `max_per_kind` the problems are only counted. The first problem of each kind is logged as a WARNING, the others at DEBUG.

### Pseudocode

```text
counts[kind] += 1                                               # [1]
if a duplicate: count it; return                                # [2]
if there are too many of this kind: warn, only once; return     # [3]
entry ← kind, reason, evaluator, generation, time               # [4]
add the outcome of the command, the traceback, the individuals  # [5]
store the entry; log it                                         # [6]
```

### Implementation

```python
def record(
    self,
    kind: str,
    reason: str,
    individuals: Sequence[tuple[Individual, str, str]],
    *,
    evaluator: object = '',
    generation: int | None = None,
    result: DebugInfo | None = None,
    seconds: float | None = None,
    traceback: str = '',
) -> None:
    from byron.classes.evaluator import _without_header

    # [step 1]
    self._has_news = True
    self.counts[kind] = self.counts.get(kind, 0) + 1
    # the header holds the time of the dump
    # [step 2]
    key = (kind, *(_without_header(phenotype) for _, phenotype, _ in individuals))
    if key in self._index:
        self._index[key]['count'] += 1
        return
    # [step 3]
    recorded = self._recorded.get(kind, 0)
    if self.max_per_kind is not None and recorded >= self.max_per_kind:
        if recorded == self.max_per_kind:
            # one more than the limit, so that this is logged only once
            # [step 4]
            self._recorded[kind] = recorded + 1
            byron_logging.warning(
                "%s: %d problems of kind '%s' recorded, the next ones are only counted", self, recorded, kind
            )
        return
    self._recorded[kind] = recorded + 1
    entry: dict[str, Any] = {
        'kind': kind,
        'reason': reason,
        'count': 1,
        'evaluator': str(evaluator),
        'generation': generation,
        'seconds': seconds if result is None else result.elapsed,
    }
    # [step 5]
    if result is not None:
        entry |= {
            'command': result.cmdline,
            'returncode': result.returncode,
            'stdout': _clip(result.stdout),
            'stderr': _clip(result.stderr),
        }
    if traceback:
        entry['traceback'] = _clip(traceback)
    entry['individuals'] = [self._describe(*i) for i in individuals]
    # [step 6]
    self.entries.append(entry)
    self._index[key] = entry
    log = byron_logging.debug if recorded else byron_logging.warning
    log("%s: Problem '%s' (%s): saving the individual to %s", evaluator, kind, reason, self.path)
```

## `record_time`

Records the time of an evaluation, and keeps the individual if it is one of the slowest so far. Between equal times, the first wins.

### Implementation

```python
def record_time(self, seconds: float, individual: Individual, phenotype: str, filename: str) -> None:
    self._times.append(seconds)
    if not self.slowest:
        return
    self._has_news = True
    if len(self._heap) < self.slowest or seconds > self._heap[0][0]:
        # the number of the evaluation breaks the ties: the first wins
        item = (seconds, -len(self._times), self._describe(individual, phenotype, filename))
        (heapq.heappush if len(self._heap) < self.slowest else heapq.heapreplace)(self._heap, item)
```

## `save`

Saves the file, if there is something new since the last time. If it cannot, it logs an error and warns, and the run goes on. Called by `EvaluatorABC.__call__`.

### Implementation

```python
def save(self) -> None:
    if not self._has_news:
        return
    try:
        self.save_json(self.path)
    except (OSError, TypeError, ValueError) as problem:
        byron_logging.error("%s: Failed to save the problems: %s", self, problem)
        runtime_warning(f"{self}: Failed to save the problems: {problem} — the run continues without them")
        return
    self._has_news = False
```

## `to_json`

Returns the content of the file. The outliers are found here, from the times of all the evaluations ([`_outlier_threshold`](_outlier_threshold.md)). There is no `from_json`: a log is written, never resumed.

### Implementation

```python
def to_json(self) -> dict:
    from byron.grammar.signature import signature

    threshold = _outlier_threshold(self._times)
    return {
        'format': PROBLEMS_FORMAT,
        'byron_version': __version__,
        'date': datetime.now().isoformat(timespec='seconds'),
        'grammar': None if self._top_frame is None else signature(self._top_frame).description,
        'comment': self.comment,
        'counts': self.counts,
        'problems': self.entries,
        'outlier_threshold': threshold,
        'outliers': 0 if threshold is None else sum(t > threshold for t in self._times),
        'slowest': [
            {'seconds': t, 'outlier': threshold is not None and t > threshold, 'individual': i}
            for t, _, i in sorted(self._heap, key=lambda item: item[:2], reverse=True)
        ],
        'times': self._times,
    }
```
