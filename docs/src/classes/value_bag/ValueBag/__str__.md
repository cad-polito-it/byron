> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ValueBag.__str__
{% raw %}
Method of `ValueBag`, defined in `src/byron/classes/value_bag.py`.

## Overview

Formats all the items, hidden keys included, sorted by key, between double braces, e.g. `{{'$dump_node_info': False, 'x': 3}}`.

## Pseudocode

```text
return '{{' + join(repr(k) + ': ' + repr(self[k]) for k in sorted(all keys), ', ') + '}}'  # (1)
```

## Steps

1. Sort all the keys and return their `repr` with the `repr` of their values, between `{{` and `}}`.
{% endraw %}
