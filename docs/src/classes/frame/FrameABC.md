# FrameABC

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/frame.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/frame.py) |
| **Code time** | 26-Dec-2026 14:04:09 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* (plus uncommitted changes) |
| **Doc time** | 26-Dec-2026 14:04:09 |

## Overview

The abstract base class of the frames, the syntactic elements that structure the grammar without producing text (sequences, alternatives, bunches); it derives from [`SElement`](../selement/SElement.md) and [`Paranoid`](../paranoid/Paranoid.md). The factories set the class attribute `DEPTH_LIMIT` (how many instances may be nested in each other, `None` for no limit, set by [`bnf`](../../grammar/bnf/bnf.md) and checked by [`_recursive_unroll`](../../operators/graph_tools/_recursive_unroll.md)) and `STRIP` (how the text of the subtree is processed, `None` to leave it as it is, set by `bnf` too and used by `_dump_frame_list` in [`Individual`](../individual/Individual.md)).

## \_\_init\_\_

Calls the parent constructor and creates an empty list of checks.

## \_\_str\_\_

Magic method: the name of the Python class.

## valid

A property: always `True`; a `TODO` in the source.

## successors

An abstract property: the classes of the elements that may follow the frame in the syntactic tree, defined by the subclasses.

## run\_paranoia\_checks

Delegates to the parent: always `True`.

## shannon

A property: the hash of the class, as a list.
