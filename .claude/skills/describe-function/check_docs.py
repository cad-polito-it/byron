"""Mark the notes of docs/src whose function changed after the note was written.

Run from the top of the repository: ``python3 .claude/skills/describe-function/check_docs.py [--dry-run] [NAME ...]``.
Each ``NAME`` is a function (``save_checkpoint``), a method (``Individual.clone``) or a note path; none means all notes.
"""

import ast
import subprocess
import sys
from pathlib import Path

ROOT = Path.cwd()
NOTES = ROOT / 'docs' / 'src'
SOURCES = ROOT / 'src' / 'byron'
WARNING = '> **OUTDATED:** the code changed after this note was written. Run `/describe-function {name}` to update it.'
MARKER = '> **OUTDATED:**'


def git(*args: str) -> str:
    """Run a git command at the top of the repository and return its output."""
    return subprocess.run(['git', *args], cwd=ROOT, capture_output=True, text=True, check=False).stdout


def locate(note: Path) -> tuple[Path, str | None, str] | None:
    """Map a note to its source file, its class (if a method) and its function name."""
    parts = [*note.relative_to(NOTES).parent.parts, note.stem]
    # a function is FILE/NAME, a method is FILE/Class/method (FILE may be a module at the top of the package)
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
    found = [n for n in body if isinstance(n, ast.FunctionDef | ast.AsyncFunctionDef) and n.name == name]
    if not found:
        return None
    return (min(min([n.lineno, *(d.lineno for d in n.decorator_list)]) for n in found), max(n.end_lineno for n in found))


def code_time(path: Path, first: int, last: int) -> float:
    """Latest change of the lines: commit time, or the file's mtime for uncommitted lines."""
    out = git('blame', '-w', '--line-porcelain', '-L', f'{first},{last}', '--', str(path))
    latest = 0.0
    for line in out.splitlines():
        if line.startswith('committer-time '):
            latest = max(latest, float(line.split()[1]))
        elif line[:40] == '0' * 40:  # uncommitted lines
            latest = max(latest, path.stat().st_mtime)
    return latest


def note_time(note: Path) -> float:
    """Time of the last commit of the note, or its mtime if it has uncommitted changes."""
    if git('status', '--porcelain', '--', str(note)).strip():
        return note.stat().st_mtime
    return float(git('log', '-1', '--format=%ct', '--', str(note)).strip() or 0)


def selected(note: Path, names: list[str]) -> bool:
    """Tell whether the note matches one of the command line arguments."""
    if not names:
        return True
    label = '.'.join(note.relative_to(NOTES).parts[-2:]).removesuffix('.md')  # Class.method, or FILE.NAME
    return any(n == note.stem or label.endswith(n) or Path(n).resolve() == note.resolve() for n in names)


def main() -> None:
    """Check the notes, mark the outdated ones, and print one line per note that needs attention."""
    args = sys.argv[1:]
    dry_run = '--dry-run' in args
    names = [a for a in args if a != '--dry-run']
    counts = dict(ok=0, outdated=0, unmapped=0)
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
        elif code_time(path, *span(path, cls, name)) > note_time(note):  # ty: ignore[not-iterable]
            lines = text.split('\n')
            lines[1:1] = ['', WARNING.format(name=label)]
            if not dry_run:
                note.write_text('\n'.join(lines), encoding='utf-8')
            print(f'outdated ({"would mark" if dry_run else "marked"}): {note.relative_to(ROOT)}')
        else:
            counts['ok'] += 1
            continue
        counts['outdated'] += 1
    print(f'summary: {counts["ok"]} up to date, {counts["outdated"]} outdated, {counts["unmapped"]} unmapped')


if __name__ == '__main__':
    main()
