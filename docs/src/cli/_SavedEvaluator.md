# _SavedEvaluator

Class.

| | |
| --- | --- |
| Source | `cli.py` |
| Code last changed | `12a1bf8`, 2026-12-24, version 0.8a2.dev0 (feat(cli): pick the most recent checkpoint by time, then generation) |
| Page written | 2026-12-24 |

## Overview

An [`EvaluatorABC`](../classes/evaluator/EvaluatorABC.md) that only holds the statistics saved in a checkpoint, to show them with `time_stats` and `fitness_stats`. It cannot evaluate. Created by [`_saved_evaluator`](_saved_evaluator.md).

## \_\_init\_\_

Creates the evaluator and stores its name.

## \_\_str\_\_

Magic method: the name.

## evaluate\_population

Raises `NotImplementedError`.
