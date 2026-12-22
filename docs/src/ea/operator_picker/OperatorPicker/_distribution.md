# OperatorPicker._distribution

Private method of `OperatorPicker`, defined in `src/byron/ea/operator_picker.py`. Added on 22-Dec-2026.

## Overview

Returns the probability of each operator to be picked next, as a dict from the index of the operator to its probability. The operators left out, e.g., those in quarantine, have none. It changes nothing and draws no random number, so `_select` uses it to pick and `table` to show it. A single entry, with probability 1, is a pick that needs no draw: the fallback during an outage, the operator released first when all are in quarantine, the first operator not tried since its last quarantine, or the only candidate. Otherwise the probabilities are those of `_weights`.

## Pseudocode

```text
if outage and fallback ≠ None: return {fallback: 1}                         # (1)
C ← [k | t ≥ arms[k].until]                                                 # (2)
if C = ∅: return {argmin_k arms[k].until: 1}                                # (2)
for k in C: if arms[k].tries = 0: return {k: 1}                             # (3)
if |C| = 1: return {the only one: 1}                                        # (4)
return _weights(C)                                                          # (5)
```

## Steps

1. During an outage, the fallback operator, if one was given.
2. The candidates are the operators whose quarantine is over. If there are none, the operator whose quarantine ends first.
3. The first candidate not tried since its last quarantine, so that every operator is tried before the bandit speaks.
4. A single candidate has no competitor.
5. The softmax of the indices, flattened during an outage.
