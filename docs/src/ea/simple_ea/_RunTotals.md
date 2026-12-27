# _RunTotals

| 🖌️ |  |
| --- | --- |
| **Source** | [`ea/simple_ea.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/ea/simple_ea.py) |
| **Code time** | 27-Dec-2026 14:08:25 |
| **Commit** | uncommitted changes |
| **Doc time** | 27-Dec-2026 14:08:25 |

## Overview

The totals of a run of [`simple_ea`](simple_ea.md), over all its sessions if it was resumed: the time elapsed, the fitness calls, the evaluations recorded with their time and failures, the outcomes of the genetic operators (without the initializers), and the machines used. `to_json` gives them, for the checkpoint (`ea_state['run']`) and for [`_run_summary`](_run_summary.md).

The evaluator and the operators may have been used before the run, so a total is the one saved by the previous sessions plus what the counter gained since the object was created. The pauses between the sessions are not counted. If the machine is not the last one saved ([`_machine_signature`](_machine_signature.md)), a WARNING says that the statistics on time could be meaningless.

## Pseudocode

```text
start ← start of the session − time saved
base ← current counters − counters saved
machines ← machines saved
if this machine is not the last one: warn if there was one; append it
to_json: time since start, machines, current counters − base
```

## Implementation

```python
class _RunTotals:
    def __init__(
        self, evaluator: EvaluatorABC, operators: Sequence[Callable], start: int, saved: dict | None = None
    ) -> None:
        saved = saved or dict()
        self._evaluator = evaluator
        self._operators = operators
        self.start = start - round(saved.get('elapsed', 0) * 1e9)
        self._base = {k: v - saved.get(k, 0) for k, v in self._counters().items()}
        self.machines: list[str] = list(saved.get('machines', ()))
        machine = _machine_signature()
        if self.machines and self.machines[-1] != machine:
            byron_logging.warning(
                "SimpleEA: the machine changed: expected %s, found %s"
                + " — the final statistics on time could be meaningless",
                self.machines[-1],
                machine,
            )
        if not self.machines or self.machines[-1] != machine:
            self.machines.append(machine)

    def _counters(self) -> dict[str, float]:
        stats = [op.stats for op in self._operators]
        return {
            'fitness_calls': self._evaluator.fitness_calls,
            # only some evaluators record times and failures
            'timed_calls': len(self._evaluator._eval_times),
            'timed_seconds': sum(self._evaluator._eval_times),
            'failed_calls': self._evaluator._eval_failures,
            'operator_calls': sum(s.calls for s in stats),
            'successes': sum(s.successes for s in stats),
            'failures': sum(s.failures for s in stats),
            'aborts': sum(s.aborts for s in stats),
        }

    def to_json(self) -> dict:
        totals = {k: v - self._base[k] for k, v in self._counters().items()}
        return {'elapsed': (perf_counter_ns() - self.start) / 1e9, 'machines': list(self.machines)} | totals
```
