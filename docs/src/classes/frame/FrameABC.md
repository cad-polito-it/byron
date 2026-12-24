# FrameABC

Class.

| | |
| --- | --- |
| Source | `classes/frame.py` |
| Code last changed | `ff19574`, 2026-12-24, version 0.8a2.dev0 (style(src): annotate and document the code, and keep the earlier fixes) |
| Page written | 2026-12-24 |

## Overview

The abstract base class of the frames, the syntactic elements that structure the grammar without producing text (sequences, alternatives, bunches); it derives from [`SElement`](../selement/SElement.md) and [`Paranoid`](../paranoid/Paranoid.md). Two class attributes are set by the framework: `DEPTH_LIMIT` (how many instances may be nested in each other, `None` for no limit, set by [`bnf`](../../framework/bnf/bnf.md) and checked by [`_recursive_unroll`](../../operators/graph_tools/_recursive_unroll.md)) and `BYRON_OPERATOR` (the operator, `|` or `-`, and the id of a frame built by [`combine_elements`](../../framework/framework/combine_elements.md); `None` for the other frames).

## \_\_init\_\_

Calls the parent constructor and creates an empty list of checks.

## \_\_str\_\_

Magic method: the name of the Python class.

## valid

A property: always `True`; a `TODO` in the source.

## successors

An abstract property: the classes of the elements that may follow the frame in the structure tree, defined by the subclasses.

## run\_paranoia\_checks

Delegates to the parent: always `True`.

## shannon

A property: the hash of the class, as a list.
