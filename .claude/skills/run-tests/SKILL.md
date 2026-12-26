---
name: run-tests
description: Run Byron tests as the user asks: the whole suite or a selection of tests (paths, files, test ids, -k), with or without --all, under no optimization, -O, -OO, or all three. Use it when the user runs /run-tests, or asks to run some tests, a test, all the tests, or tests with -O or -OO. It works out the scope and the modes, then calls the pytest agent.
argument-hint: "[TESTS] [-O | -OO | all modes] [--all]"
model: haiku
effort: low
---

# Run tests

Repo `~/Repos/byron`. This skill decides what to run and calls the `pytest` agent with a precise request. The agent runs the tests and writes the report; relay its report to the user.

## Read the request

Work out two things.

SCOPE:

- The whole suite ("all the tests", "the whole suite", "run the tests" with nothing named): SCOPE is `whole suite`.
- A selection: SCOPE is the paths and test ids, from the top of the repository. A path or a test id (`file.py::test_name`) goes as given. A bare test name becomes a test id: find its file with Grep (`grep -rn "def test_name\b" test`); if several files match, use them all and say so in the reply. A keyword or a topic ("the checkpoint tests") becomes `-k 'EXPRESSION'`, in single quotes.
- `--all` (the slow tests marked `avoidable`) only when the user asks for it: "with --all", "including the slow ones".

MODES:

- nothing, or "no -O", "normal", "none": `none`
- "-O", "optimized", "PYTHONOPTIMIZE=1": `-O`
- "-OO", "PYTHONOPTIMIZE=2": `-OO`
- "all modes", "every level", "all optimize levels": `all`
- Nothing given: `all` for the whole suite, `none` for a selection.

## Call the agent

Call the Agent tool with `subagent_type` set to `pytest`, and a prompt that states both fields in the form the agent expects:

```
SCOPE: whole suite
MODES: all
```

or

```
SCOPE: test/byron/grammar/test_grammar_frame.py
MODES: -O
```

End the SCOPE line with `with --all` only when the user explicitly asks for it, e.g. `SCOPE: whole suite, with --all`; otherwise never mention `--all` in the prompt.

Do not run the tests yourself: the agent does it, and it owns the report file. Do not add other instructions to the prompt. A request with several selections or several mode sets ("the grammar tests with -O, and everything without") is one agent call per pair.

## Reply

Show the agent's report. If the agent stopped without a result, say so and give the reason it reported.
