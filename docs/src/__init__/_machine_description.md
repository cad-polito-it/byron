# _machine_description

Function, defined in `src/byron/__init__.py`.

## Overview

Describes the machine in one line, for the third line of `welcome`: the version of Python, the operating system and its release, then the processor, the cores and the memory, e.g., `Python 3.15.3 on Darwin 27.3.0 · Apple M5, 10 cores, 32 GiB RAM`. It never fails: what cannot be found is left out. Added on 22-Dec-2026.

## Pseudocode

```text
head ← 'Python ' + version + ' on ' + system + ' ' + release                # (1)
cpu ← sysctl machdep.cpu.brand_string (Darwin) or 'model name' in /proc/cpuinfo (Linux)   # (2)
hw ← [cpu or platform.processor() or platform.machine()]                    # (2)
try: physical, logical, memory ← psutil cores, threads and total memory     # (3)
except: logical ← os.cpu_count();  memory ← os.sysconf pages × size, or MemTotal in /proc/meminfo   # (3)
hw += ['P cores (L threads)' or 'L cores']  if logical                       # (4)
hw += ['M GiB RAM']  if memory                                              # (4)
return head + ' · ' + ', '.join(hw)                                         # (5)
```

## Steps

1. Start with the version of Python and the name and release of the operating system.
2. Get the name of the processor from `sysctl` on macOS and from `/proc/cpuinfo` on Linux; if that fails, `platform.processor()`, then the architecture.
3. Read the cores and the memory from `psutil`, if it is installed; otherwise from `os.cpu_count()` and, for the memory, `os.sysconf` or `/proc/meminfo`.
4. Add the cores (with the threads, if they differ) and the memory in GiB, if known.
5. Join the hardware with commas and append it to the head after a middle dot.
