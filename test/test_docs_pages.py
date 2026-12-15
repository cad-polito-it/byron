###################################|###|####################################
#   _____                          |   |                                   #
#  |  __ \--.--.----.-----.-----.  |===|  This file is part of Byron, an   #
#  |  __ <  |  |   _|  _  |     |  |___|  evolutionary source-code fuzzer. #
#  |____/ ___  |__| |_____|__|__|   ).(   Version 0.8a1 "Don Juan"         #
#        |_____|                    \|/                                    #
#################################### ' #####################################

# Copyright 2023-26 Giovanni Squillero and Alberto Tonda
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at:
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
# WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
#
# See the License for the specific language governing permissions and
# limitations under the License.

# =[ HISTORY ]===============================================================
# v1 / December 2026 / Claude Code (CC)

"""Checks the pages of the documentation site, built with Jekyll from docs/."""

import re
from pathlib import Path

import pytest

DOCS = Path(__file__).resolve().parents[1] / 'docs'
NOTES = DOCS / 'src'
# pages whose Liquid tags are intended
LIQUID_PAGES = {NOTES / 'index.md', *NOTES.glob('*/index.md')}


def top_level_folders() -> list[Path]:
    return sorted(p for p in NOTES.iterdir() if p.is_dir())


@pytest.mark.parametrize('folder', top_level_folders(), ids=lambda p: p.name)
def test_top_level_folder_has_its_page(folder: Path) -> None:
    """Each top-level folder of the notes has its page."""
    expected = f"---\ntitle: byron.{folder.name}\n---\n\n# `byron.{folder.name}`\n\n{{% include folder.html %}}\n"
    assert (folder / 'index.md').read_text(encoding='utf-8') == expected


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
