# _SavedEvaluator

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 24-Dec-2026 12:55:07 |
| **Commit** | [`12a1bf8`](https://github.com/cad-polito-it/byron/commit/12a1bf81ff14415007b703fa8617a1272e9fe748) *feat(cli): pick the most recent checkpoint by time, then generation* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

An [`EvaluatorABC`](../classes/evaluator/EvaluatorABC.md) that only holds the statistics saved in a checkpoint, to show them with `time_stats` and `fitness_stats`. It cannot evaluate. Created by [`_saved_evaluator`](_saved_evaluator.md).

## \_\_init\_\_

Creates the evaluator and stores its name.

## \_\_str\_\_

Magic method: the name.

## evaluate\_population

Raises `NotImplementedError`.
