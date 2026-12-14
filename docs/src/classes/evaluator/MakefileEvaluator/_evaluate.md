# MakefileEvaluator._evaluate

Private method of `MakefileEvaluator`, defined in `/src/byron/classes/evaluator.py`.

## Overview

Evaluates one phenotype: in a new temporary directory, links the Makefile and the required files, writes the phenotype, runs `make`, and returns the completed process. A non-zero exit status, a timeout or an empty output raise, and stop the run (known bug M6).

## Pseudocode

```text
with a temporary directory D (prefix 'byron_'):                              # (1)
    for f in [makefile, *required_files]:                                    # (2)
        assert f exists                                                      # (2)
        symlink base_dir/f → D/f                                             # (2)
    write phenotype to D/filename                                            # (3)
    r ← run [make_command, *make_flags] in D, check = True, timeout          # (4)
    if not r.stdout: raise ChildProcessError                                 # (5)
return r                                                                     # (6)
```

## Steps

1. Create a temporary directory, removed at the end even if cleanup errors occur.
2. In paranoia mode, check that each file exists in the current directory, then link it into the temporary one from the base directory recorded at creation. Symbolic links may need extra permissions on Windows.
3. Write the phenotype under `filename`.
4. Run `make` with its flags in the temporary directory, capturing its output as text; a non-zero status raises `CalledProcessError`, a timeout `TimeoutExpired`.
5. If the standard output is empty, raise `ChildProcessError`, quoting the standard error if any.
6. Return the completed process.
