# provide_tags

Function.

| | |
| --- | --- |
| Source | `tools/providers.py` |
| Code last changed | `ff19574`, 2026-12-24, version 0.8a2.dev0 (style(src): annotate and document the code, and keep the earlier fixes) |
| Page written | 2026-12-24 |

## Overview

Makes sure that the genome has the computed node attributes (tags) wanted, calling the provider of each tag that has not run on this graph yet (or all, with `force`). The providers that ran are remembered in the graph attribute `_providers`. Returns `True` if every tag was already there, `False` if some provider ran. In paranoia mode it is an error to ask for a tag without a provider.

## Pseudocode

```text
result ← True                                                              # [1]
for tag ∈ desired_tags:                                                    # [2]
    assert tag ∈ KNOWN_PROVIDERS                                           # [2]
    provider ← KNOWN_PROVIDERS[tag]                                        # [3]
    if force ∨ provider has not run: provider(G); remember it; result ← False   # [4]
return result                                                              # [5]
```

## Implementation

```python
def provide_tags(G: nx.MultiDiGraph, *desired_tags: str, force: bool = False) -> bool:
    # [step 1]
    result = True
    for tag in desired_tags:
        # [step 2]
        # paranoia only
        assert tag in KNOWN_PROVIDERS, f"{PARANOIA_VALUE_ERROR}: No provider for tag '{tag}'"
        # [step 3]
        # `_path` and `_typepath` share a provider, which runs once
        provider = KNOWN_PROVIDERS[tag]
        # [step 4]
        if force or provider not in G.graph[ATTRIBUTE_PROVIDERS]:
            provider(G)
            G.graph[ATTRIBUTE_PROVIDERS].add(provider)
            result = False
    # [step 5]
    return result
```
