---
title: Function notes
---

# Function notes

One note for each function and method of Byron, with an overview, the pseudocode and the steps. The folders mirror `src/byron/`: `ea/checkpoint/save_checkpoint` describes `save_checkpoint` in `src/byron/ea/checkpoint.py`, and `classes/individual/Individual/clone` the method `clone` of the class `Individual` in `src/byron/classes/individual.py`.

{% assign notes = site.pages | where_exp: "note", "note.path contains 'src/'" | sort: "path" %}
{% for note in notes %}{% unless note.path == page.path %}
- [`{{ note.path | remove_first: 'src/' | remove: '.md' }}`]({{ note.url | relative_url }}){% endunless %}{% endfor %}
