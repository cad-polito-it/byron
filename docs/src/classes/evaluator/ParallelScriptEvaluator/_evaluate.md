# ParallelScriptEvaluator._evaluate

Private method of `ParallelScriptEvaluator`, defined in `/src/byron/classes/evaluator.py`.

## Overview

Evaluates one phenotype: in a new temporary directory, links the required files, writes the phenotype, and runs the script with the flags, the phenotype file name and the required files as arguments. Unlike `MakefileEvaluator`, it does not raise on a non-zero exit status: it returns a `DebugInfo` with the command line, the outputs, the exit status and the directory, which is already deleted when the caller reads it (PROBLEMS.md L29).

## Pseudocode

```text
with a temporary directory D (prefix 'byron_'):                                    # (1)
    for f in other_required_files: assert f exists;  symlink base_dir/f → D/f      # (2)
    write phenotype to D/filename                                                  # (3)
    r ← run [script, *flags, filename, *other_required_files] in D, check = False  # (4)
return DebugInfo(cmdline, r.stdout, r.stderr, r.returncode, D)                     # (5)
```

## Steps

1. Create a temporary directory.
2. In paranoia mode, check that each required file exists, then link it into the temporary directory.
3. Write the phenotype under `filename`.
4. Run the script in the temporary directory, capturing its output as text, without raising on failure; a timeout still raises `TimeoutExpired`.
5. Return the command line, the standard output and error, the exit status and the path of the directory.
