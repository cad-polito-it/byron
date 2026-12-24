# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""Checks the pages of the documentation site, built with Jekyll from docs/."""

import re
from pathlib import Path

import pytest

import byron

DOCS = Path(__file__).resolve().parents[1] / 'docs'
NOTES = DOCS / 'src'
# pages whose Liquid tags are intended
LIQUID_PAGES = {NOTES / 'index.md', *NOTES.glob('*/index.md'), *(DOCS / f'{n}.md' for n in ('classes', 'functions', 'files'))}


def top_level_folders() -> list[Path]:
    return sorted(p for p in NOTES.iterdir() if p.is_dir())


@pytest.mark.parametrize('folder', top_level_folders(), ids=lambda p: p.name)
def test_top_level_folder_has_its_page(folder: Path) -> None:
    """Each top-level folder of the notes has its page, with a description of the module."""
    head = f"---\ntitle: byron.{folder.name}\n---\n\n# `byron.{folder.name}`\n\n"
    text = (folder / 'index.md').read_text(encoding='utf-8')
    assert text.startswith(head) and text.endswith("\n\n{% include folder.html %}\n")
    description = text[len(head) : -len("\n\n{% include folder.html %}\n")]
    assert description.strip() and '\n' not in description, "describe the module in one paragraph, one to three sentences"


def test_deeper_folders_have_no_page() -> None:
    """Only the top-level folders have a page."""
    assert list(NOTES.glob('*/*/**/index.md')) == []


def test_underscore_folders_are_published() -> None:
    """Jekyll publishes names that start with '_' only if included."""
    config = (DOCS / '_config.yml').read_text(encoding='utf-8')
    missing = sorted({p.name for p in NOTES.rglob('_*') if p.is_dir()} - set(re.findall(r'"([^"]+)"', config)))
    assert not missing, f"add {missing} to the 'include' list of docs/_config.yml"


def test_no_stray_liquid() -> None:
    """Liquid runs on every page: '{{' and '{%' must be in raw blocks."""
    stray = list()
    for page in DOCS.rglob('*.md'):
        if page in LIQUID_PAGES:
            continue
        text = re.sub(r'{% raw %}.*?{% endraw %}', '', page.read_text(encoding='utf-8'), flags=re.S)
        if '{{' in text or '{%' in text:
            stray.append(str(page.relative_to(DOCS)))
    assert not stray, f"wrap the braces in {{% raw %}}…{{% endraw %}}: {stray}"


def test_builtin_operators_have_their_notes() -> None:
    """Each built-in operator, generated ones included, has its note."""
    missing = [
        f'{op.__module__.rsplit(".", 1)[-1]}/{op.__name__}.md'
        for op in byron.status.get_operators()
        if op.__module__.startswith('byron.operators.')
        and not (NOTES / 'operators' / op.__module__.rsplit('.', 1)[-1] / f'{op.__name__}.md').is_file()
    ]
    assert not missing, f"describe the operators in docs/src/operators/: {missing}"


def test_navigation_targets_exist() -> None:
    """Each internal link of the navigation bar has its page."""
    config = (DOCS / '_config.yml').read_text(encoding='utf-8')
    urls = re.findall(r'^\s+url: (/\S*)$', config, flags=re.M)
    missing = [u for u in urls if u != '/' and not ((DOCS / f'{u.strip("/")}.md').is_file() or (DOCS / u.strip('/') / 'index.md').is_file())]
    assert urls and not missing, f"add the pages of the navigation bar to docs/: {missing}"
