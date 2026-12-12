<!--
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
# v1 / August 2023 / Squillero (GX)
-->

# MEMO

> ┏━┏━━┓━━━━━━━━━━━━━━━━━━┓  
> ┃━┃┏┓┃━━━━━━━━━━━━━━━━━━┃  
> ┃━┃┗┛┗┓┏┓━┏┓┏━┓┏━━┓┏━┓━━┃  
> ┃━┃┏━┓┃┃┃━┃┃┃┏┛┃┏┓┃┃┏┓┓━┃  
> ┃━┃┗━┛┃┃┗━┛┃┃┃━┃┗┛┃┃┃┃┃━┃  
> ┃━┗━━━┛┗━┓┏┛┗┛━┗━━┛┗┛┗┛━┃  
> ┃━┏━━━━━━┛┃━━━━━━━━━━━━━┃  
> ┗━┗━━━━━━━┛━━━━━━━━━━━━━┛  

## Publish (old)

```shell
bumpver update
poetry build
poetry publish
```

## Publish (new)

```shell
uv tool install keyring
keyring set https://upload.pypi.org/legacy/ __token__

uvx bumpver update
uv build
uvx twine upload dist/*
```

## Publish (uv)

```shell
# prerequisite
security add-generic-password -a "$USER" -s "pypi-token" -w "pypi-XXX"

uvx bumpver update
rm dist/*; uv build
UV_PUBLISH_TOKEN=$(security find-generic-password -a "$USER" -s "pypi-token" -w) uv publish
```

## Coverage

```
uv run coverage run --branch -m pytest; uv run coverage html
```

## Conventional Commits

- Core Types (Trigger Releases): These types usually trigger a version bump in semantic versioning (SemVer) and appear directly in automated changelogs.
  - feat (Feature): A new feature being introduced to the codebase. This corresponds to a MINOR version bump in SemVer. Example: feat(auth): add Google OAuth2 login support 
  - fix (Bug Fix): A bug fix for the user or system. This corresponds to a PATCH version bump in SemVer. Example: fix(api): resolve memory leak on websocket connection
- Structural & Maintenance Types: These types are used for changes that don't directly modify production application logic or add user-facing features. They generally do not trigger a version bump.
  - chore: Routine database maintenance, tool updates, or configuration changes that don't modify source code or tests (e.g., updating .gitignore). Example: chore: bump dependencies in package.json 
  - build: Changes that affect the build system, package management, or external dependencies. Example: build(deps): migrate from poetry to uv
  - ci: Changes to CI/CD configuration files and scripts (e.g., GitHub Actions, GitLab CI, Jenkins). Example: ci: add parallel testing to github workflow 
  - docs: Documentation-only changes (e.g., updating the README.md or inline code comments). Example: docs: update installation instructions
  - style: Changes that do not affect the meaning of the code (white-space, formatting, missing semi-colons, linting fixes). Example: style: run prettier formatter across codebase
  - refactor: A code change that neither fixes a bug nor adds a feature. It’s strictly about rewriting code for readability, performance, or technical debt. Example: refactor: simplify user validation logic
  - perf (Performance): A code change that explicitly improves performance (speed, memory usage). Example: perf: optimize SQL queries for dashboard loading 
  - test: Adding missing tests or correcting existing tests. Example: test: add unit tests for payment gateway
