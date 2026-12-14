# Age.to_json

Method of `Age`, defined in `/src/byron/classes/individual.py`.

## Overview

Returns the age of an individual as JSON-able data: the generation of birth and the apparent age.

## Pseudocode

```text
return {birth: self.birth, apparent_age: self.apparent_age}  # (1)
```

## Steps

1. Return a dictionary with the two fields.
