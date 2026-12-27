# _run_summary

| 🖌️ |  |
| --- | --- |
| **Source** | [`ea/simple_ea.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/ea/simple_ea.py) |
| **Code time** | 27-Dec-2026 14:08:25 |
| **Commit** | uncommitted changes |
| **Doc time** | 27-Dec-2026 14:08:25 |

## Overview

Describes a whole run of [`simple_ea`](simple_ea.md), once it is over, on three lines:

```text
Gen 20 (max_generation) ┈ 🧬 50/50 ┈ 𝐻 9.1791
⌛ 0:02:23 ┈ f() 1,762 (643 failed, 36%) ┈ 281.78 ms/call ┈ 12.3 calls/s (3.5× parallel)
Genetic operators: 👍31 👎240 😐149 ❌210
```

The first has the generation, the stopping condition that was met, the distinct genotypes over the number of individuals, and the [entropy of the population](../../classes/population/Population.md#entropy). The second has the wall-clock time of the run (with decimals only in the first minute), the fitness calls, the mean time of a call, the calls per second (or per minute, if less than one), and how many evaluations were running at once, on average, if more than one. The failures and the mean time come from the evaluators that record them; the number of machines is added if the run was resumed on a different one. The third has the operator calls that were successes (👍), failures (👎), neither (😐), and aborts (❌).

## Pseudocode

```text
t ← totals of the run
last ← generation (reason), distinct / size, entropy
evaluations ← time, fitness calls (failures), mean time, speed (parallelism), machines if > 1
neutral ← calls − aborts − successes − failures
return [last, evaluations, outcomes]
```

## Implementation

```python
def _run_summary(population: Population, totals: _RunTotals, reason: str) -> list[str]:
    t = totals.to_json()
    last = [
        f"Gen {population.generation:,} ({reason})",
        # equal individuals have the same genotype
        f"🧬 {len(set(population.individuals))}/{len(population)}",
        f"𝐻 {population.entropy:.4f}",
    ]

    elapsed = _elapsed(totals.start)
    # the decimals are noise after the first minute
    evaluations = [f"⌛ {elapsed if t['elapsed'] < 60 else elapsed[:-3]}"]
    calls = f"f() {t['fitness_calls']:,}"
    if t['failed_calls']:
        calls += f" ({t['failed_calls']:,} failed, {t['failed_calls'] / t['timed_calls']:.0%})"
    evaluations.append(calls)
    if t['timed_calls']:
        evaluations.append(f"{_format_seconds(t['timed_seconds'] / t['timed_calls'])}/call")
    if t['fitness_calls']:
        rate = t['fitness_calls'] / t['elapsed']
        speed = f"{rate:,.1f} calls/s" if rate >= 1 else f"{60 * rate:,.1f} calls/min"
        # the evaluations running at once, on average
        parallelism = t['timed_seconds'] / t['elapsed']
        evaluations.append(speed + (f" ({parallelism:.1f}× parallel)" if parallelism > 1 else ''))
    if (machines := len(set(totals.machines))) > 1:
        evaluations.append(f"⚠️ {machines} machines")

    # neither better nor worse than all the parents
    neutral = t['operator_calls'] - t['aborts'] - t['successes'] - t['failures']
    return [
        ' ┈ '.join(last),
        ' ┈ '.join(evaluations),
        f"Genetic operators: 👍{t['successes']:,} 👎{t['failures']:,} 😐{neutral:,} ❌{t['aborts']:,}",
    ]
```
