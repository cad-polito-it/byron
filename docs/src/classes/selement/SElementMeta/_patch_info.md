> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# SElementMeta._patch_info

Private method of `SElementMeta`, defined in `src/byron/classes/selement.py`.

## Overview

Sets the display name and the tags of a syntactic element class, and optionally a custom id. The display name is `Kind❬name❭` (or `Kind❰name❱` with a custom id), where the kind defaults to `Macro` or `Frame`; a name ending in `#` gets a counter appended, so `foo#` becomes `foo#1`, `foo#2`, … The tags always start with `byron`. The factories call it on every class they create.

## Pseudocode

```text
if custom_class_id:                                              # (1)
    cls.BYRON_CLASS_ID ← custom_class_id;  B ← '❰❱'              # (1)
    assert not name;  name ← custom_class_id                     # (1)
else: B ← '❬❭'                                                   # (1)
if not name: name ← cls.__name__                                 # (2)
if name ends with '#':                                           # (3)
    name ← name + IDS.next('name:' + name)                       # (3)
if cls is a Macro: kind ← kind or 'Macro';  tag ← tag or FRAMEWORK      # (4)
else if cls is a frame: kind ← kind or 'Frame';  tag ← tag or FRAMEWORK # (4)
else if cls is a parameter: tag ← tag or 'parameter'                    # (4)
cls.BYRON_CLASS_NAME ← kind + B[0] + name + B[1] if kind else name      # (5)
cls.BYRON_CLASS_TAGS ← ('byron',) + tag                                 # (6)
```

## Steps

1. With a custom id, set it as the class id, use the `❰❱` brackets, and use the id as name; giving both `name` and a custom id fails a paranoia check. Otherwise use the `❬❭` brackets.
2. Default the name to the Python class name.
3. If the name ends with `#`, append the next number for that name, from `IDS` (key `name:<name>`), e.g. `FrameSequence#3`.
4. Choose the default kind and tag from the kind of class: macros and frames get the kind `Macro` or `Frame` and the tag `framework`; parameters get no kind and the tag `parameter`.
5. Set the display name, with the kind and the brackets if there is a kind, or the bare name otherwise.
6. Set the tags: `byron` followed by the given tag or tags.
