"""Mark the notes of docs/src whose code changed after the note was written, or give the facts for a new note.

Run from the top of the repository:

- ``python3 .claude/skills/describe-code/check_docs.py [--dry-run] [NAME ...]`` marks the outdated notes, and, with no
  NAME, also lists the functions and classes that have no page; it ends with the list of what to describe;
- ``python3 .claude/skills/describe-code/check_docs.py --info NAME`` prints the header facts of a note;
- ``python3 .claude/skills/describe-code/check_docs.py --header NAME [KIND]`` prints the title, the kind (only for the operators) and the header table of a page.

Each ``NAME`` is a function (``save_checkpoint``), a class (``OperatorPicker``), a method (``Individual.clone``) or a
note path; none means all notes.
"""

import ast
import datetime
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path.cwd()
NOTES = ROOT / 'docs' / 'src'
SOURCES = ROOT / 'src' / 'byron'
WARNING = '> **OUTDATED:** the code changed after this note was written. Run `/describe-code {name}` to update it.'
MARKER = '> **OUTDATED:**'
TIME_FORMAT = '%d-%b-%Y %H:%M:%S'  # the Code time and the Doc time of the header
GITHUB = 'https://github.com/cad-polito-it/byron'


def git(*args: str) -> str:
    """Run a git command at the top of the repository and return its output."""
    return subprocess.run(['git', *args], cwd=ROOT, capture_output=True, text=True, check=False).stdout


def locate(note: Path) -> tuple[Path, str | None, str] | None:
    """Map a note to its source file, its class (if a method) and its function name."""
    parts = [*note.relative_to(NOTES).parent.parts, note.stem]
    # a function or a class is FILE/NAME, a method (legacy notes) is FILE/Class/method; FILE may be a top-level module
    candidates = [
        (SOURCES.joinpath(*parts[:-1]).with_suffix('.py'), None, parts[-1]),
        (SOURCES.joinpath(*parts[:-2]).with_suffix('.py'), parts[-2], parts[-1]),
    ]
    for path, cls, name in candidates:
        if path.is_file() and span(path, cls, name):
            return path, cls, name
    return None


def span(path: Path, cls: str | None, name: str) -> tuple[int, int] | None:
    """First and last line of a function or method, decorators included (setters are merged)."""
    tree = ast.parse(path.read_text(encoding='utf-8'))
    body = tree.body
    if cls is not None:
        body = next((n.body for n in tree.body if isinstance(n, ast.ClassDef) and n.name == cls), list())
    found = [n for n in body if isinstance(n, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef) and n.name == name]
    if not found:
        return None
    return (
        min(min([n.lineno, *(d.lineno for d in n.decorator_list)]) for n in found),
        max(n.end_lineno for n in found),
    )


def code_time(path: Path, first: int, last: int) -> float:
    """Latest change of the lines: commit time, or the file's mtime for uncommitted lines."""
    out = git('blame', '-w', '--line-porcelain', '-L', f'{first},{last}', '--', str(path))
    latest = 0.0
    current = ''
    for line in out.splitlines():
        if re.match(r'^[0-9a-f]{40} ', line):
            current = line[:40]
            if current == '0' * 40:  # uncommitted lines (git gives them the time of now)
                latest = max(latest, path.stat().st_mtime)
        elif line.startswith('committer-time ') and current != '0' * 40:
            latest = max(latest, float(line.split()[1]))
    return latest


def note_time(note: Path) -> float:
    """Time the note was written: its ``Doc time`` row, else the time of its last commit or its mtime."""
    row = re.search(r'^\| \*\*Doc time\*\* \| (\S+ \S+) \|$', note.read_text(encoding='utf-8'), re.M)
    if row:
        return datetime.datetime.strptime(row[1], TIME_FORMAT).timestamp()
    if git('status', '--porcelain', '--', str(note)).strip():
        return note.stat().st_mtime
    return float(git('log', '-1', '--format=%ct', '--', str(note)).strip() or 0)


def selected(note: Path, names: list[str]) -> bool:
    """Tell whether the note matches one of the command line arguments."""
    if not names:
        return True
    label = '.'.join(note.relative_to(NOTES).parts[-2:]).removesuffix('.md')  # Class.method, or FILE.NAME
    return any(n == note.stem or label.endswith(n) or Path(n).resolve() == note.resolve() for n in names)


def find(name: str) -> tuple[Path, str | None, str]:
    """Find the source of a function, a class or a method (``Class.method``) by name."""
    file, _, name = name.rpartition('::')
    cls, _, short = name.rpartition('.')
    where = file.removeprefix('src/byron/')
    hits = [
        (path, cls or None, short)
        for path in sorted(SOURCES.rglob('*.py'))
        if (not where or path.relative_to(SOURCES).as_posix() == where) and span(path, cls or None, short)
    ]
    if len(hits) != 1:
        sys.exit(f'{name}: expected exactly one definition, found {[str(p.relative_to(ROOT)) for p, _, _ in hits]}')
    return hits[0]


def info(name: str) -> None:
    """Print the facts for the header of a note: source path, last change of the code, version, today."""
    path, cls, short = find(name)
    first, last = span(path, cls, short)  # ty: ignore[not-iterable]
    out = git('blame', '-w', '--line-porcelain', '-L', f'{first},{last}', '--', str(path))
    commits: dict[str, int] = dict()  # commit -> committer time
    current = ''
    dirty = False
    for line in out.splitlines():
        if re.match(r'^[0-9a-f]{40} ', line):
            current = line[:40]
        elif line.startswith('committer-time '):
            if current == '0' * 40:
                dirty = True
            else:
                commits[current] = int(line.split()[1])
    print(f'source:  {path.relative_to(SOURCES)}  (lines {first}-{last})')
    if commits:
        sha = max(commits, key=commits.__getitem__)
        subject = git('log', '-1', '--format=%s', sha).strip()
        print(f'commit:  {sha[:7]} ({sha}), {datetime.datetime.fromtimestamp(commits[sha]):{TIME_FORMAT}}, "{subject}"')
    else:
        print('commit:  none (the code is not committed)')
    if dirty:
        print('dirty:   some lines are uncommitted: say so in the header')
    print(f'now:     {datetime.datetime.now():{TIME_FORMAT}}')
    if (
        cls is None
        and short
        and any(isinstance(n, ast.ClassDef) and n.name == short for n in ast.parse(path.read_text()).body)
    ):
        print('methods (name, first-last):')
        node = next(n for n in ast.parse(path.read_text()).body if isinstance(n, ast.ClassDef) and n.name == short)
        for member in node.body:
            if isinstance(member, ast.FunctionDef | ast.AsyncFunctionDef):
                start = min([member.lineno, *(d.lineno for d in member.decorator_list)])
                print(f'  {member.name}  {start}-{member.end_lineno}')


def missing() -> list[tuple[Path, str]]:
    """Top-level functions and classes of src/byron that have no page (``FILE/NAME.md``) yet."""
    todo = []
    for path in sorted(SOURCES.rglob('*.py')):
        tree = ast.parse(path.read_text(encoding='utf-8'))
        names = dict.fromkeys(
            n.name for n in tree.body if isinstance(n, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef)
        )
        page_dir = NOTES / path.relative_to(SOURCES).with_suffix('')
        todo += [(path, name) for name in names if not (page_dir / f'{name}.md').is_file()]
    return todo


def header(name: str, kind: str | None = None) -> None:
    """Print the title, the kind and the header table of the page of a function or a class."""
    path, cls, short = find(name)
    first, last = span(path, cls, short)  # ty: ignore[not-iterable]
    out = git('blame', '-w', '--line-porcelain', '-L', f'{first},{last}', '--', str(path))
    commits: dict[str, int] = dict()
    current, dirty = '', False
    for line in out.splitlines():
        if re.match(r'^[0-9a-f]{40} ', line):
            current = line[:40]
            dirty = dirty or current == '0' * 40
        elif line.startswith('committer-time ') and current != '0' * 40:
            commits[current] = int(line.split()[1])
    if kind is None:
        node = next(n for n in ast.parse(path.read_text()).body if getattr(n, 'name', None) == short)
        kind = 'Class' if isinstance(node, ast.ClassDef) else 'Function'
    info, code_time_, note = '—', '—', 'not committed'
    if commits:
        sha = max(commits, key=commits.__getitem__)
        subject = git('log', '-1', '--format=%s', sha).strip().replace('|', '\\|')
        info, note = f'[`{sha[:7]}`]({GITHUB}/commit/{sha})', subject
        code_time_ = f'{datetime.datetime.fromtimestamp(commits[sha]):{TIME_FORMAT}}'
    if dirty:
        note += ' (plus uncommitted changes)'
    print(f'# {short}\n')
    if kind not in ('Class', 'Function'):  # only the kinds of the operators are worth a line
        print(f'{kind}.\n')
    print('| 🖌️ |  |\n| --- | --- |')
    print(f'| **Source** | [`{path.relative_to(SOURCES)}`]({GITHUB}/blob/alpha/src/byron/{path.relative_to(SOURCES)}) |')
    print(f'| **Code time** | {code_time_} |')
    print(f'| **Commit** | {info} *{note}* |')
    print(f'| **Doc time** | {datetime.datetime.now():{TIME_FORMAT}} |\n')


def main() -> None:
    """Check the notes, mark the outdated ones, and print one line per note that needs attention."""
    args = sys.argv[1:]
    if args[:1] == ['--header']:
        header(args[1], args[2] if len(args) > 2 else None)
        return
    if args[:1] == ['--info']:
        info(args[1])
        return
    dry_run = '--dry-run' in args
    names = [a for a in args if a != '--dry-run']
    counts = dict(ok=0, outdated=0, unmapped=0)
    # what to describe: (source file, class or function name); a method asks for its whole class
    todo: dict[tuple[Path, str], str] = dict()
    for note in sorted(NOTES.rglob('*.md')):
        if note.name == 'index.md' or not selected(note, names):
            continue
        text = note.read_text(encoding='utf-8')
        target = locate(note)
        if target is None:
            counts['unmapped'] += 1
            print(f'unmapped (function gone or generated): {note.relative_to(ROOT)}')
            continue
        path, cls, name = target
        label = f'{cls}.{name}' if cls else name
        if MARKER in text:
            print(f'outdated (already marked): {note.relative_to(ROOT)}')
            todo[path, cls or name] = 'outdated'
        elif code_time(path, *span(path, cls, name)) > note_time(note):  # ty: ignore[not-iterable]
            lines = text.split('\n')
            lines[1:1] = ['', WARNING.format(name=label)]
            if not dry_run:
                note.write_text('\n'.join(lines), encoding='utf-8')
            print(f'outdated ({"would mark" if dry_run else "marked"}): {note.relative_to(ROOT)}')
            todo[path, cls or name] = 'outdated'
        else:
            counts['ok'] += 1
            continue
        counts['outdated'] += 1
    if not names:
        for path, name in missing():
            todo.setdefault((path, name), 'new')
    print(f'summary: {counts["ok"]} up to date, {counts["outdated"]} outdated, {counts["unmapped"]} unmapped')
    print(f'to describe: {len(todo)}')
    for (path, name), why in sorted(todo.items()):
        print(f'  {why:8} {path.relative_to(ROOT)}::{name}')


if __name__ == '__main__':
    main()
