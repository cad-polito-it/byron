# _machine_description

| 🖌️ |  |
| --- | --- |
| **Source** | [`__init__.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/__init__.py) |
| **Code time** | 22-Dec-2026 15:17:33 |
| **Commit** | [`f79aede`](https://github.com/cad-polito-it/byron/commit/f79aedeabbc4ad7f367037f66e45efd0fe9ec698) *feat(sys)!: rename log_operators to operators_log and polish reports* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Returns two lines for the welcome: the host (processor, cores, physical and threads, and memory) and the environment (Python version, marked as free-threaded for such a build, OS and release). Every source is optional and never an error: `psutil` if available, else `os` and, on Linux, `/proc`; whatever is missing is skipped. Used by `welcome`.

## Pseudocode

```text
cpu ← brand string (sysctl on macOS, /proc/cpuinfo on Linux), '' on failure         # [1]
hardware ← [cpu or platform.processor() or platform.machine()]                       # [2]
try: physical, logical, memory ← psutil                                              # [3]
else: logical ← os.cpu_count(); memory ← sysconf, or /proc/meminfo on Linux           # [4]
if logical: hardware += cores (and threads)                                          # [5]
if memory: hardware += GiB of RAM                                                    # [6]
python ← 'Python …', + ' (free-threaded)' if Py_GIL_DISABLED                         # [7]
return join(hardware) + ' · ' + python + ' on OS release'                            # [7]
```

## Implementation

```python
def _machine_description() -> tuple[str, str]:
    import os
    import platform
    import re
    import subprocess
    import sysconfig
    from pathlib import Path

    # [step 1]
    # the processor: platform.processor() is empty or just 'arm' on many systems
    cpu = ''
    try:
        if platform.system() == 'Darwin':
            # NOTE[GX]: UTF-8 whatever the locale (25-dec-2026)
            cpu = subprocess.run(
                ['sysctl', '-n', 'machdep.cpu.brand_string'], capture_output=True, encoding='utf-8', errors='replace', timeout=2
            ).stdout.strip()
        elif platform.system() == 'Linux':
            # NOTE[GX]: UTF-8 whatever the locale (25-dec-2026)
            info = Path('/proc/cpuinfo').read_text(encoding='utf-8')
            cpu = re.search(r'^model name\s*:\s*(.+)$', info, re.M)[1].strip()
    except Exception:
        pass
    # [step 2]
    # the architecture is the fallback when the name of the processor is unknown
    hardware = [cpu or platform.processor() or platform.machine()]

    # [step 3]
    # cores and memory
    physical = logical = memory = None
    try:
        import psutil

        physical, logical = psutil.cpu_count(logical=False), psutil.cpu_count(logical=True)
        memory = psutil.virtual_memory().total
    except Exception:
        # [step 4]
        # without psutil
        logical = os.cpu_count()
        try:
            memory = os.sysconf('SC_PAGE_SIZE') * os.sysconf('SC_PHYS_PAGES')
        except Exception:
            try:
                # NOTE[GX]: UTF-8 whatever the locale (25-dec-2026)
                info = Path('/proc/meminfo').read_text(encoding='utf-8')
                memory = int(re.search(r'^MemTotal:\s*(\d+) kB', info, re.M)[1]) * 1024
            except Exception:
                pass
    # [step 5]
    if logical:
        hardware.append(
            f'{physical} cores ({logical} threads)' if physical and physical != logical else f'{logical} cores'
        )
    # [step 6]
    if memory:
        hardware[-1] += f' with {memory / 2**30:,.0f} GiB RAM'
    # [step 7]
    # NOTE[GX]: two lines, the host and the environment, instead of one; a
    # free-threaded build of Python is said to be so (27-dec-2026)
    python = f'Python {platform.python_version()}'
    if sysconfig.get_config_var('Py_GIL_DISABLED'):
        python += ' (free-threaded)'
    return f"Host: {', '.join(hardware)}", f'Env:  {python} on {platform.system()} {platform.release()}'
```
