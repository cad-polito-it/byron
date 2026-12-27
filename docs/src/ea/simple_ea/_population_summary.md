# _population_summary

| 🖌️ |  |
| --- | --- |
| **Source** | [`ea/simple_ea.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/ea/simple_ea.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 14:00:13 |

## Overview

Describes the population and the run on one line, for the log of [`simple_ea`](simple_ea.md):

`Gen 12 ┈ 𝐻 2.3512 ┈ σ 0.350 ┈ 🧬 48/50 ┈ 👍3 👎12 ❌4 ┈ f() 1,300 ┈ ⌛ 0:00:43.58 (last 3.21s)`

The fields are the generation, the [entropy of the population](../../classes/population/Population.md#entropy), the strength of the mutations, the distinct genotypes over the number of individuals, the successes (👍), failures (👎) and aborts (❌) of the operator calls of the generation, the fitness calls, the wall-clock time of the run (with that of the previous sessions, if resumed) and, in brackets, that of the last generation. The outcomes are missing at generation 0 and when resuming; the time of the last generation when resuming.

## Pseudocode

```text
data ← generation, entropy, strength, distinct / size    # [1]
if outcomes: data += [successes, failures, aborts]      # [2]
data += [fitness calls]                                 # [3]
data += [time since start, time of the generation]      # [3]
return data joined by ┈                                 # [4]
```

## Implementation

```python
def _population_summary(
    population: Population,
    evaluator: EvaluatorABC,
    strength: float,
    start: int,
    generation_start: int | None = None,
    outcomes: tuple[int, int, int] | None = None,
) -> str:
    # [step 1]
    data = [
        f"Gen {population.generation:,}",
        f"𝐻 {population.entropy:.4f}",
        f"σ {strength:.3f}",
        # equal individuals have the same genotype
        f"🧬 {len(set(population.individuals))}/{len(population)}",
    ]
    # [step 2]
    if outcomes:
        successes, failures, aborts = outcomes
        data.append(f"👍{successes:,} 👎{failures:,} ❌{aborts:,}")
    # [step 3]
    data.append(f"f() {evaluator.fitness_calls:,}")
    time = f"⌛ {_elapsed(start)}"
    if generation_start is not None:
        time += f" (last {(perf_counter_ns() - generation_start) / 1e9:.2f}s)"
    data.append(time)
    # [step 4]
    return ' ┈ '.join(data)
```
