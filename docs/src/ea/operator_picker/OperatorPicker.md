# OperatorPicker

| 🖌️ |  |
| --- | --- |
| **Source** | [`ea/operator_picker.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/ea/operator_picker.py) |
| **Code time** | 22-Dec-2026 12:51:02 |
| **Commit** | [`de4cbf1`](https://github.com/cad-polito-it/byron/commit/de4cbf17145b14c2635315bffbe2353449dbf578) *feat(ea): show the operator picker table, inactive operators on request* |
| **Doc time** | 24-Dec-2026 14:00:13 |

## Overview

Picks the genetic operators of [`simple_ea`](../simple_ea/simple_ea.md) with a dynamic outcome bandit (DMAB): each operator is an arm, and the picks are biased random, with the probability of each operator given by the bandit. It has two layers. The safety layer is a circuit breaker per operator (quarantine after too many aborts, with exponential backoff) plus a global outage guard that routes to `fallback_arm` or flattens the probabilities. The adaptation layer is a discounted UCB over the non-abort outcomes (failure, neutral, success), turned into probabilities with a softmax. Aborts are a health signal, kept out of the utility. The full policy and the meaning of every argument are in the class docstring and in [`docs/evolution.md`](../../../evolution.md).

`simple_ea` creates the picker at the start of a run with [`population.operators`](../../classes/population/Population.md) and the keyword arguments of `operator_picker_init`, calls `pick` once per offspring call and `update` at the end of each generation, and saves it in the checkpoint with `init_to_json` and `to_json`. Outcomes come late (aborts at once, the others after the evaluation), so the picker follows the global `stats` of the operators and observes their deltas. The defaults were chosen on onemax-like runs (about 30 operators, `lambda_=20`), where many operators can never apply to the grammar: `max_consecutive_aborts=3` and `backoff_multiplier=4` cut the calls wasted on them from 42% to 28% of a 30-generation run, against 93% with the `Estimator` it replaced. The arguments are checked by `assert`s, so in paranoia mode only.

## \_\_init\_\_

Sets up the picker: it checks the arguments, stores the parameters, and creates one arm per operator with an empty history. The global outage window starts empty and the clock of the pulls at 0.

### Pseudocode

```text
assert operators ≠ ∅, |utilities| = 3, 0 < gamma ≤ 1, exploration ≥ 0, …   # [1]
store the parameters; backoff_multiplier as a float                          # [2]
fallback ← index of fallback_arm in operators, or None                       # [3]
arms ← [_Arm(o, deque(maxlen=abort_window)) for o ∈ operators]               # [4]
for arm ∈ arms: arm.take_snapshot(calls, aborts, successes, failures)        # [5]
global ← deque(maxlen=global_window); t ← 0; last ← None; outage ← False     # [6]
abort_rate ← 0; report_level ← global_max_abort_rate                        # [6]
flatten ← 0                                                                  # [6]
```

### Implementation

```python
def __init__(self, operators, *, utilities=(0.0, 0.5, 1.0), gamma=0.98, ...):
    # [step 1]
    # one assert per argument, with a PARANOIA_VALUE_ERROR message: at least one
    # operator; three utilities (failure, neutral, success); gamma in (0, 1]; exploration
    # >= 0; temperature > 0; positive integers for the streak, the window, its minimum and
    # the first cooldown; min_abort_samples <= abort_window; cooldown_steps <=
    # max_cooldown_steps; backoff_multiplier >= 1; 1 <= global_min_samples <= global_window;
    # both abort rates in (0, 1]; fallback_arm among the operators
    assert len(operators) > 0, f"{PARANOIA_VALUE_ERROR}: no operators: expected at least one"
    assert 0 < gamma <= 1, f"{PARANOIA_VALUE_ERROR}: invalid gamma {gamma!r}: expected a value in (0, 1]"
    # ...

    # [step 2]
    # store the parameters (the window sizes live in the deques of step 4 and 6)
    self._utilities = tuple(float(u) for u in utilities)
    self._gamma = gamma
    self._exploration = exploration
    self._temperature = temperature
    self._max_consecutive_aborts = max_consecutive_aborts
    self._min_abort_samples = min_abort_samples
    self._max_abort_rate = max_abort_rate
    self._cooldown_steps = cooldown_steps
    # a float, so that a huge power overflows instead of growing forever
    # (OverflowError is caught in _quarantine)
    self._backoff_multiplier = float(backoff_multiplier)
    self._max_cooldown_steps = max_cooldown_steps
    self._global_min_samples = global_min_samples
    self._global_max_abort_rate = global_max_abort_rate
    # [step 3]
    # the fallback operator is kept as an index
    self._fallback = None if fallback_arm is None else list(operators).index(fallback_arm)

    # [step 4]
    # one arm per operator, in the given order
    self._arms = [_Arm(o, deque(maxlen=abort_window)) for o in operators]
    # [step 5]
    # first snapshot: only the calls made from now on are observed
    for arm in self._arms:
        arm.take_snapshot(*_COUNTERS)
    # [step 6]
    # empty global window, clock of the pulls at 0, no pending pick, no outage
    self._global = deque(maxlen=global_window)
    self._t = 0
    self._last = None
    self._outage = False
    # the abort rate at the last pick, and the one to be reported
    self._abort_rate = 0.0
    self._report_level = global_max_abort_rate
    # how much the working operators are flattened toward uniform
    self._flatten = 0.0
```

## operators

A property. Returns the operators, in the order of the picker, which is the order of the arms and of the indices used everywhere else.

```python
@property
def operators(self) -> list[Callable]:
    return [arm.operator for arm in self._arms]
```

## pick

Returns the operator to call next. [`simple_ea`](../simple_ea/simple_ea.md) calls it once per offspring call, `lambda_` times per generation.

### Pseudocode

```text
if last ≠ None: _observe_calls(last)       # [1]
last ← _select()                           # [2]
return arms[last].operator                 # [3]
```

### Implementation

```python
def pick(self) -> Callable:
    # [step 1]
    # observe the call made after the previous pick, if any, so that its abort
    # reaches the circuit breaker before the next choice
    if self._last is not None:
        self._observe_calls(self._last)
    # [step 2]
    # choose; this draws one random number from rrandom, unless there is no
    # choice
    self._last = self._select()
    # [step 3]
    return self._arms[self._last].operator
```

## update

Resolves the outcomes of the calls at the end of a generation, once the offspring are evaluated: their fitness gives the successes and the failures.

### Pseudocode

```text
for k: _observe_calls(k)                                         # [1]
for k, arm:                                                      # [2]
    deltas ← arm.take_snapshot(successes, failures)              # [2]
    if arm.pending = 0: continue                                 # [3] e.g., quarantined
    neutral ← max(0, pending − successes − failures)             # [4]
    _observe_outcomes(k, failures, neutral, successes)           # [4]
    pending ← 0                                                  # [5]
last ← None                                                      # [6]
```

### Implementation

```python
def update(self) -> None:
    # [step 1]
    # observe the calls of every operator, including the last one of the
    # generation
    for k in range(len(self._arms)):
        self._observe_calls(k)
    for k, arm in enumerate(self._arms):
        # [step 2]
        # the new successes and failures since the last snapshot
        deltas = arm.take_snapshot('successes', 'failures')
        # [step 3]
        # nothing waits for an outcome, e.g., the operator was quarantined:
        # its old outcomes go
        if arm.pending == 0:
            continue
        # [step 4]
        # the pending calls with neither a success nor a failure are neutral
        successes, failures = deltas['successes'], deltas['failures']
        self._observe_outcomes(k, failures, max(0, arm.pending - successes - failures), successes)
        # [step 5]
        arm.pending = 0
    # [step 6]
    # no call is awaiting observation
    self._last = None
```

## \_select

Selects the next operator, as an index. It first updates the outage state from the global window, logging an outage when it starts, at DEBUG, or at INFO when the abort rate reaches the report level, and then draws from the distribution of `_distribution`. A distribution with a single entry is no choice, so no random number is consumed.

### Pseudocode

```text
rate ← mean(global) if |global| ≥ global_min_samples else 0                     # [1]
outage ← rate ≥ global_max_abort_rate                                           # [1]
report ← outage ∧ rate ≥ report_level > self.abort_rate                         # [2]
if report ∨ (outage ∧ ¬self.outage): log at info if report, else at debug        # [2]
if report: report_level ← 1 − (1 − report_level) · (1 − global_max_abort_rate)   # [2]
if self.outage ∧ ¬outage: log at debug, flatten ← 0                              # [2]
self.outage, self.abort_rate ← outage, rate                                      # [2]
if outage: flatten ← min(1, flatten + 0.02)                                      # [3]
distribution ← _distribution()                                                   # [4]
if |distribution| = 1: return its only key                                       # [5] no draw
return weighted_choice(keys, probabilities)                                      # [6]
```

### Implementation

```python
def _select(self) -> int:
    # [step 1]
    # an outage: enough calls in the global window, and almost all aborted
    rate = 0.0
    if len(self._global) >= self._global_min_samples:
        rate = sum(self._global) / len(self._global)
    outage = rate >= self._global_max_abort_rate
    # [step 2]
    # at INFO only when the rate reaches the report level, which then rises;
    # the end of an outage resets the flattening
    report = outage and rate >= self._report_level > self._abort_rate
    if report or (outage and not self._outage):
        log = byron_logging.info if report else byron_logging.debug
        log(...)
    if report:
        self._report_level = 1 - (1 - self._report_level) * (1 - self._global_max_abort_rate)
    if self._outage and not outage:
        byron_logging.debug("OperatorPicker: the operators no longer abort in bulk")
        self._flatten = 0.0
    self._outage = outage
    self._abort_rate = rate
    # [step 3]
    # as long as the outage lasts, flatten a little more at each pick
    # (from none to all in 50 picks)
    if outage:
        self._flatten = min(1.0, self._flatten + _FLATTEN_STEP)

    # [step 4]
    # the distribution is a method of its own, to show it in `table`
    distribution = self._distribution()
    # [step 5]
    # a single entry is no choice: no random number is consumed
    if len(distribution) == 1:
        return next(iter(distribution))
    # [step 6]
    return rrandom.weighted_choice(list(distribution), list(distribution.values()))
```

## \_distribution

The probability of each operator to be picked next, as a dict; the operators left out (e.g., in quarantine) have none. It draws no random number.

### Pseudocode

```text
if outage ∧ fallback ≠ None: return {fallback: 1}                  # [1]
candidates ← {k : t ≥ until_k}                                     # [2]
if candidates = ∅: return {argmin_k until_k: 1}                    # [3] probe the one released first
for k ∈ candidates: if tries_k = 0: return {k: 1}                  # [4] not tried yet
if |candidates| = 1: return {candidates[0]: 1}                     # [5]
return _weights(candidates)                                        # [6]
```

### Implementation

```python
def _distribution(self) -> dict[int, float]:
    # [step 1]
    # an outage with a fallback: route to it
    if self._outage and self._fallback is not None:
        return {self._fallback: 1.0}
    # [step 2]
    # the operators not in quarantine
    candidates = [k for k, arm in enumerate(self._arms) if self._t >= arm.until]
    # [step 3]
    # every operator is quarantined: probe the one released first
    if not candidates:
        return {min(range(len(self._arms)), key=lambda k: self._arms[k].until): 1.0}
    # [step 4]
    # an operator not tried since its last quarantine goes first
    for k in candidates:
        if self._arms[k].tries == 0:
            return {k: 1.0}
    # [step 5]
    # the only candidate
    if len(candidates) == 1:
        return {candidates[0]: 1.0}
    # [step 6]
    # otherwise, the softmax of the UCB indices
    return self._weights(candidates)
```

## \_indices

Computes the discounted UCB index of each candidate, which must have been tried. The index is the mean utility plus an exploration bonus that grows with the total count and shrinks with the count of the operator.

### Pseudocode

```text
(mean_k, N_k) ← _estimate(k), for k ∈ candidates                   # [1]
L ← ln(max(Σ N_k, 2))                                              # [2]
index_k ← mean_k + exploration · √(L / N_k)                        # [3]
```

### Implementation

```python
def _indices(self, candidates: list[int]) -> dict[int, float]:
    # [step 1]
    estimates = {k: self._estimate(k) for k in candidates}
    # [step 2]
    # the total count, at least 2, so that the logarithm is positive
    log_total = log(max(sum(count for _, count in estimates.values()), 2))
    # [step 3]
    # mean utility plus exploration bonus
    return {k: mean + self._exploration * sqrt(log_total / count) for k, (mean, count) in estimates.items()}
```

## \_weights

The probability of each candidate: the softmax of the indices, flattened toward uniform for the working operators during an outage.

### Pseudocode

```text
index ← _indices(candidates)                                        # [1]
p_k ← exp((index_k − max index) / temperature) / Σ                  # [2]
working ← {k ∈ candidates : arm_k.working}                          # [3]
if working ≠ ∅ ∧ flatten > 0:                                       # [4]
    share ← mean of p_k over working                                # [4]
    p_k ← (1 − flatten) · p_k + flatten · share, for k ∈ working    # [4]
return p                                                            # [5]
```

### Implementation

```python
def _weights(self, candidates: list[int]) -> dict[int, float]:
    # [step 1]
    indices = self._indices(candidates)
    # [step 2]
    # softmax, shifted by the maximum for numerical stability
    top = max(indices.values())
    raw = {k: exp((index - top) / self._temperature) for k, index in indices.items()}
    total = sum(raw.values())
    weights = {k: w / total for k, w in raw.items()}
    # [step 3]
    # the operators that have given offspring
    working = [k for k in candidates if self._arms[k].working]
    # [step 4]
    # flattening keeps the total probability of the working operators; the
    # operators with only aborts are left as they are
    if working and self._flatten > 0:
        share = sum(weights[k] for k in working) / len(working)
        for k in working:
            weights[k] = (1 - self._flatten) * weights[k] + self._flatten * share
    # [step 5]
    return weights
```

## \_estimate

Returns the mean utility and the effective count of a tried operator. Operators with only aborts or only pending outcomes have no measured mean, so they get a conventional one (the lowest and the highest utility, respectively).

### Pseudocode

```text
if n + pending < ε: return (min utility, tries)        # [1] only aborts
if n < ε: return (max utility, pending)                # [2] offspring, all pending
return (s / n, n + pending)                            # [3]
```

### Implementation

```python
def _estimate(self, k: int) -> tuple[float, float]:
    arm = self._arms[k]
    # [step 1]
    # only aborts: no evidence of utility, so it is retried less and less often
    if arm.n + arm.pending < _NEGLIGIBLE:
        return min(self._utilities), arm.tries
    # [step 2]
    # offspring, all pending: the most optimistic mean, so that the picks are
    # spread
    if arm.n < _NEGLIGIBLE:
        return max(self._utilities), arm.pending
    # [step 3]
    # the discounted mean, and the pending calls count in N
    return arm.s / arm.n, arm.n + arm.pending
```

## \_observe\_calls

Observes the calls of an operator since the last snapshot, as one pull per call. The statistics are global, so calls made outside the picker count as well.

### Pseudocode

```text
deltas ← arm.take_snapshot(calls, aborts)                           # [1]
aborts ← min(Δaborts, Δcalls)                                       # [2]
repeat Δcalls − aborts times: _observe_pull(k, aborted=False)       # [3]
repeat aborts times: _observe_pull(k, aborted=True)                 # [4]
```

### Implementation

```python
def _observe_calls(self, k: int) -> None:
    # [step 1]
    deltas = self._arms[k].take_snapshot('calls', 'aborts')
    # [step 2]
    # guards against a reset of the statistics
    aborts = min(deltas['aborts'], deltas['calls'])
    # [step 3]
    # normally one call since the last pick; the order of more is lost, and the
    # non-aborts go first
    for _ in range(deltas['calls'] - aborts):
        self._observe_pull(k, aborted=False)
    # [step 4]
    for _ in range(aborts):
        self._observe_pull(k, aborted=True)
```

## \_observe\_pull

Observes one call of an operator, and trips its circuit breaker when needed. Only an operator that has never given offspring can be quarantined: for the others, aborts are bad luck.

### Pseudocode

```text
if n + pending ≥ ε: global.append(aborted)                          # [1] has given offspring
t ← t + 1; tries ← tries + 1; window.append(aborted)                # [2]
if ¬aborted: streak ← 0; pending ← pending + 1; return              # [3]
streak ← streak + 1                                                 # [4]
if arm.working: return                                              # [5] never quarantined
too_many ← |window| ≥ min_abort_samples ∧ mean(window) > max_abort_rate   # [6]
if streak ≥ max_consecutive_aborts ∨ too_many: _quarantine(k)       # [7]
```

### Implementation

```python
def _observe_pull(self, k: int, *, aborted: bool) -> None:
    arm = self._arms[k]
    # [step 1]
    # only an operator that has given offspring feeds the outage guard: many
    # operators cannot apply to a grammar at all
    if arm.n + arm.pending >= _NEGLIGIBLE:
        self._global.append(aborted)
    # [step 2]
    self._t += 1
    arm.tries += 1
    arm.window.append(aborted)
    # [step 3]
    # a call with offspring: its outcome is pending until `update`
    if not aborted:
        arm.streak = 0
        arm.pending += 1
        return
    # [step 4]
    arm.streak += 1
    # [step 5]
    # NOTE[GX]: an operator that gave offspring once is never quarantined, its
    # aborts are random (22-dec-2026)
    if arm.working:
        return
    # [step 6]
    # too many aborts in the window, once it holds enough calls
    too_many = len(arm.window) >= self._min_abort_samples and (sum(arm.window) / len(arm.window) > self._max_abort_rate)
    # [step 7]
    if arm.streak >= self._max_consecutive_aborts or too_many:
        self._quarantine(k)
```

## \_quarantine

Quarantines an operator for `cooldown_steps * backoff_multiplier ** strike` calls, at most `max_cooldown_steps`. It also clears the utility statistics of the operator, which restarts from a clean slate when released.

### Pseudocode

```text
cooldown ← cooldown_steps · backoff^strike, ∞ on overflow           # [1]
cooldown ← ⌈min(cooldown, max_cooldown_steps)⌉                      # [2]
until ← t + cooldown; strike ← strike + 1                           # [3]
n, s, hist, pending, tries ← 0, 0, [0, 0, 0], 0, 0; window ← ∅      # [4] streak stays
log at debug                                                        # [5]
```

### Implementation

```python
def _quarantine(self, k: int) -> None:
    arm = self._arms[k]
    # [step 1]
    # the multiplier is a float, so a huge power raises OverflowError
    try:
        cooldown = self._cooldown_steps * self._backoff_multiplier**arm.strike
    except OverflowError:
        cooldown = inf
    # [step 2]
    cooldown = ceil(min(cooldown, self._max_cooldown_steps))
    # [step 3]
    arm.until = self._t + cooldown
    arm.strike += 1
    # [step 4]
    # a repaired operator starts from a clean slate; the streak stays, so that
    # one more abort reopens the breaker at once
    arm.n, arm.s, arm.hist, arm.pending, arm.tries = 0.0, 0.0, [0.0, 0.0, 0.0], 0, 0
    arm.window.clear()
    # [step 5]
    byron_logging.debug("OperatorPicker: %s disabled for %d calls (strike %d)", ...)
```

## \_observe\_outcomes

Adds a batch of resolved outcomes to the statistics of an operator: m outcomes count as m discounted observations, each at the mean utility of the batch (the expectation over all their orderings).

### Pseudocode

```text
m ← failures + neutral + successes; if m = 0: return                # [1]
decay ← γ^m; weight ← m if γ = 1 else (1 − decay) / (1 − γ)         # [2]
fractions ← (failures, neutral, successes) / m                      # [3]
n ← decay · n + weight                                              # [4]
s ← decay · s + weight · Σ utility · fraction                       # [4]
hist ← decay · hist + weight · fractions                            # [4]
```

### Implementation

```python
def _observe_outcomes(self, k: int, failures: int, neutral: int, successes: int) -> None:
    # [step 1]
    m = failures + neutral + successes
    if m == 0:
        return
    arm = self._arms[k]
    # [step 2]
    # the sum of the discounts of m observations, in closed form
    decay = self._gamma**m
    weight = m if self._gamma == 1 else (1 - decay) / (1 - self._gamma)
    # [step 3]
    fractions = (failures / m, neutral / m, successes / m)
    # [step 4]
    arm.n = decay * arm.n + weight
    arm.s = decay * arm.s + weight * sum(u * f for u, f in zip(self._utilities, fractions))
    arm.hist = [decay * h + weight * f for h, f in zip(arm.hist, fractions)]
```

## table

The probability and the index of each operator as a Rich table, one row per operator, in the order of the picker. The probability is that of the next pick; the index is the discounted UCB index, a dash for operators in quarantine or not tried yet. The operators that cannot be picked are left out unless `inactive` is true, and then they are dimmed.

### Pseudocode

```text
distribution ← _distribution()                                      # [1]
tried ← {k : t ≥ until_k ∧ tries_k > 0}; indices ← _indices(tried)  # [2]
table ← Table with columns Operator, Probability, Index             # [3]
for k, arm:                                                         # [4]
    p ← distribution.get(k, 0)
    if p = 0 ∧ ¬inactive: skip
    add row (name, p as %, index_k or –), dim if p = 0              # [5]
return table                                                        # [6]
```

### Implementation

```python
def table(self, inactive: bool = False) -> Table:
    # [step 1]
    # NOTE[GX]: show the internal status of the picker, without the inactive
    # operators unless asked (22-dec-2026)
    distribution = self._distribution()
    # [step 2]
    tried = [k for k, arm in enumerate(self._arms) if self._t >= arm.until and arm.tries > 0]
    indices = self._indices(tried) if tried else dict()
    # [step 3]
    table = Table(title="Operator Picker", title_style='bold', box=box.SQUARE)
    table.add_column("Operator", no_wrap=True)
    table.add_column("Probability", justify='right')
    table.add_column("Index", justify='right')
    # [step 4]
    for k, arm in enumerate(self._arms):
        probability = distribution.get(k, 0.0)
        if not probability and not inactive:
            continue
        # [step 5]
        table.add_row(
            arm.operator.__name__,
            f'{100 * probability:.1f}%',
            f'{indices[k]:.3f}' if k in indices else '–',
            style=None if probability else 'dim',
        )
    # [step 6]
    return table
```

## init\_to\_json

A static method: the arguments of a picker as JSON-able data, to save them with the population. The `fallback_arm` operator becomes its key ([`operator_key`](../../registry/operator_key.md)); the other arguments are numbers.

### Pseudocode

```text
data ← copy of init, or {}                                          # [1]
if data.fallback_arm ≠ None: data.fallback_arm ← its key            # [2]
return data                                                         # [3]
```

### Implementation

```python
@staticmethod
def init_to_json(init: dict | None) -> dict:
    # [step 1]
    # NOTE[GX]: the arguments are saved with the population (22-dec-2026)
    data = dict(init or dict())
    # [step 2]
    if data.get('fallback_arm') is not None:
        data['fallback_arm'] = operator_key(data['fallback_arm'])
    # [step 3]
    return data
```

## init\_from\_json

A static method: the arguments saved by `init_to_json`. The key of the `fallback_arm` becomes its operator again, among [`operators`](../../cli/operators.md); it is dropped if it is not there anymore.

### Pseudocode

```text
init ← copy of data                                                 # [1]
if 'fallback_arm' ∈ init:                                           # [2]
    fallback ← the operator of that key, or None                    # [2]
    if fallback ≠ None: init.fallback_arm ← fallback                # [3]
return init                                                         # [4]
```

### Implementation

```python
@staticmethod
def init_from_json(operators: Sequence[Any], data: dict) -> dict:
    # [step 1]
    init = dict(data)
    # [step 2]
    # the key is always removed
    if 'fallback_arm' in init:
        key = init.pop('fallback_arm')
        fallback = match_operators([key], operators).get(key)
        # [step 3]
        # a fallback that is not among the operators is dropped
        if fallback is not None:
            init['fallback_arm'] = fallback
    # [step 4]
    return init
```

## from\_saved

A class method: a picker made of the arguments and the state that were saved (a `fallback_arm` that is not among the operators is ignored).

```python
@classmethod
def from_saved(cls, operators: Sequence[Any], init: dict, state: dict) -> Self:
    picker = cls(operators, **cls.init_from_json(operators, init))
    picker.from_json(state)
    return picker
```

## to\_json

The internal state as JSON-able data, to resume a run: the clock, the global window, the pending pick (by operator key), the outage, reporting and flattening state, and one entry per arm, keyed by the module and qualified name of the operator ([`operator_key`](../../registry/operator_key.md)).

```python
def to_json(self) -> dict:
    return {
        't': self._t,
        'global': list(self._global),
        'last': None if self._last is None else operator_key(self._arms[self._last].operator),
        'outage': self._outage,
        'abort_rate': self._abort_rate,
        'report_level': self._report_level,
        'flatten': self._flatten,
        'arms': {
            operator_key(arm.operator): {
                'n': arm.n,
                's': arm.s,
                'hist': list(arm.hist),
                'pending': arm.pending,
                'tries': arm.tries,
                'streak': arm.streak,
                'window': list(arm.window),
                'until': arm.until,
                'strike': arm.strike,
                'seen': dict(arm.seen),
            }
            for arm in self._arms
        },
    }
```

## from\_json

Restores the state saved by `to_json`; operators no longer present in the saved state start fresh, and saved ones that are no longer among the operators are ignored. The keys are matched by [`match_operators`](../../registry/match_operators.md), which also accepts the plain names of older checkpoints.

### Pseudocode

```text
t, global ← saved                                                   # [1]
last ← index of the saved operator, or None if gone                 # [2]
outage, flatten ← saved (flatten defaults to 0)                     # [2]
abort_rate, report_level ← saved, or their initial values           # [2]
for arm ∈ arms:                                                     # [3]
    saved ← data.arms[arm key]; if none: continue                   # [3] a new operator starts fresh
    copy n, s, hist, pending, tries, streak, window, until, strike, seen   # [4]
```

### Implementation

```python
def from_json(self, data: dict) -> None:
    # [step 1]
    self._t = data['t']
    self._global.clear()
    self._global.extend(data['global'])
    # [step 2]
    operators = [arm.operator for arm in self._arms]
    last = match_operators([data['last']], operators).get(data['last'])
    self._last = None if last is None else operators.index(last)
    self._outage = data['outage']
    self._abort_rate = data.get('abort_rate', 0.0)
    self._report_level = data.get('report_level', self._global_max_abort_rate)
    # older checkpoints have no flattening
    self._flatten = data.get('flatten', 0.0)
    # [step 3]
    arms = {op: data['arms'][key] for key, op in match_operators(data['arms'], operators).items()}
    for arm in self._arms:
        saved = arms.get(arm.operator)
        if saved is None:
            continue
        # [step 4]
        # the windows are rebuilt in place, to keep their maxlen
        arm.n, arm.s, arm.hist = saved['n'], saved['s'], list(saved['hist'])
        arm.pending, arm.tries, arm.streak = saved['pending'], saved['tries'], saved['streak']
        arm.window.clear()
        arm.window.extend(saved['window'])
        arm.until, arm.strike = saved['until'], saved['strike']
        arm.seen = dict(saved['seen'])
```
