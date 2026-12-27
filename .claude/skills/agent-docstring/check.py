"""Runs the Python snippets of the docstring of `byron`, in order.

The snippets share one namespace, with `g = byron.g`, and run in a temporary
directory. Each grammar they define is sampled with `generate_individual`,
which gives up on an unsatisfiable one. Needs `gcc` in the PATH.
"""

import os
import re
import signal
import tempfile

import byron

TIMEOUT = 120  # seconds; a snippet may hang (not available on Windows)


def main() -> None:
    """Executes the snippets and samples their grammars."""
    assert byron.__doc__, "no docstring: expected to run without -OO"
    blocks = re.findall(r'^```python\n(.*?)^```', byron.__doc__, re.S | re.M)
    namespace = {'byron': byron, 'g': byron.g}
    if hasattr(signal, 'alarm'):
        signal.alarm(TIMEOUT)
    os.chdir(tempfile.mkdtemp())
    for n, block in enumerate(blocks):
        print(f"--- block {n}", flush=True)
        exec(compile(block, f'<block {n}>', 'exec'), namespace)
        for name in ('program', 'body', 'distinct', 'top_frame'):
            if re.search(rf'^{name} = ', block, re.M):
                for _ in range(30):
                    byron.op.generate_individual(top_frame=namespace[name])
    print(f"OK: {len(blocks)} blocks")


if __name__ == '__main__':
    main()
