# Problems

The individuals that make an evaluation fail are often the interesting result of a fuzzer. Every evaluator can save them, with what is needed to reproduce the problem, in a single JSON file; it can also save the slowest individuals. Nothing is saved unless you ask for it, with the option `problems`:

```python
evaluator = byron.evaluator.ParallelScriptEvaluator('./run.sh', 'test.c', default_result='-1', problems=True)
```

`True` saves in `problems.json.gz`, a string or a `Path` names the file, and a [`ProblemLog`](src/classes/problems/ProblemLog.md) gives all the options:

```python
def disagree(phenotype, fitness, result):
    """Reports the programs on which the two compilers disagree."""
    return 'disagreement' if 'MISMATCH' in result.stderr else None


problems = byron.evaluator.ProblemLog(
    'problems.json.gz',
    slowest=20,  # keep the 20 slowest individuals (default: 0)
    stderr=True,  # output on standard error is a problem (default: False)
    check=disagree,  # your own problems (default: None)
    max_per_kind=100,  # the default; None for no limit
)
```

## Going On after a Failure

By default a failed evaluation stops the run, after saving its individual. With `default_result`, the individual gets that fitness instead, and the run goes on: choose a value worse than any real one. The external evaluators take it as a string, the text the command should have written, and [`PythonEvaluator`](src/classes/evaluator/PythonEvaluator.md) as a value, converted to the type of the other fitness values. If the very first individuals all fail there is no such type yet, so write `0.0`, not `0`, for a function that returns `float`.

## What Is a Problem

A *failure* gives no usable fitness: the default result is used, or the run stops. The other problems are only *recorded*, and the fitness does not change.

| Kind | Meaning | Evaluators | Effect |
| --- | --- | --- | --- |
| `exception` | the fitness function raises an exception, or returns something that is not a fitness | Python | failure |
| `worker-crash` | a process of `joblib` dies, e.g. out of memory | Python | the run always stops |
| `crash` | the command is killed by a signal, e.g. `SIGSEGV` | external | failure |
| `exit-status` | any other exit status but 0 | external | failure |
| `timeout` | the command takes longer than `timeout` seconds | external | failure |
| `no-output` | the command succeeds, but writes nothing | external | failure |
| `bad-output` | the output is not made of numbers, or `stdout_cleaner` raises an exception | external | failure |
| `nan` | the fitness, or one of its components, is NaN | all | recorded |
| `stderr` | the command succeeds, but writes on standard error (only if asked) | external | recorded |
| your own | `check` returns a name | all | recorded |

* **Crashes under `make`.** `make` hides the signal that kills the programs it runs, and exits with 2, so in [`MakefileEvaluator`](src/classes/evaluator/MakefileEvaluator.md) a crash is an `exit-status`; the standard error tells more. A shell script reports a crash if it exits with the status of the program that crashed (128 plus the number of the signal).
* **One script for all.** [`PopulationScriptEvaluator`](src/classes/evaluator/PopulationScriptEvaluator.md) runs its script once, so when it fails there is no telling which individual did it: they are saved together, as one problem. The same holds for `worker-crash`, with all the individuals that have no result yet. Only an unreadable line, a NaN, or your own check can blame a single individual.
* **Endless loops.** `PythonEvaluator` cannot stop a function that never returns: use an external evaluator, which has a `timeout`.
* **Wrong setup.** A script that does not exist is not the fault of an individual: the run stops, and nothing is saved.

The function `check` is called on each successful evaluation, in the main process, with the phenotype, the fitness, and the outcome of the command, a [`DebugInfo`](src/classes/evaluator/DebugInfo.md) (`None` for `PythonEvaluator`).

## The Slowest Individuals

With `slowest=N`, the file holds the N slowest individuals of the whole run. The others are not kept in memory, only their times are, and the result is the same: an individual faster than N others cannot be among the slowest at the end.

An individual is marked as an *outlier* if its time is above the median plus three standard deviations, computed on the logarithm of the times, with the standard deviation estimated from the median absolute deviation. The 95% confidence interval that `byron checkpoint --time` shows would not do: it is about the mean, and shrinks as the evaluations grow, until many normal individuals are out of it. If the outliers in the whole run, which are counted, are more than N, ask for more individuals next time. Evaluations that run in parallel slow each other down, so measure again before drawing conclusions. `PopulationScriptEvaluator` only knows the time of the whole call, so it has no slowest individuals.

## The File

The file is saved at the end of each call of the evaluator that added something, ie. once per generation, also when the evaluation stops the run. An existing file is never replaced: a number is added to the name, as in `problems-1.json.gz`. If the name does not end with `.gz`, the file is plain JSON.

The same program with the same problem is saved once, and counted. After `max_per_kind` problems of a kind, the next ones are only counted. Each individual is saved with its phenotype, exactly as it was evaluated, its genotype, its operator, and its parents, as in a [checkpoint](checkpointing); standard output, standard error and traceback are cut at 100,000 characters.

## The Command Line

The command `byron`, installed with the extra `cli`, reads the files:

```shell
byron p                  # list the files of problems in the current directory
byron p --list           # the individuals in the most recent one, with their problems
byron p --slowest        # the slowest individuals, the outliers in red
byron p --export 42      # save individual 42, and show what went wrong
byron p --export 42 -re  # ... as comments at the top of the program
byron p -ea -rt -O out   # save all the individuals in out/, each with its reason
```

`byron p` is short for `byron problems`. How to choose the file, the individuals and the output is the same as for checkpoints, and is described in [Invocation](invocation). The option `--reason` (`-r`) tells what to do with what is known of the problem, ie. the kind, the reason, the command, its output, and the traceback:

| Value | Short | Effect |
| --- | --- | --- |
| none given | | show it on the screen |
| `txt` | `-rt` | save it as text, e.g. in `individual-42-reason.txt` |
| `json` | `-rj` | save it as JSON, e.g. in `individual-42-reason.json` |
| `embed` | `-re` | write it as comments at the top of the program |
| `none` | `-rn` | nothing |

The program is exported exactly as it was evaluated, so the names and the line numbers in the messages match it; with `embed`, the lines move down.
