#!/usr/bin/env python3
"""Offline preflight of a checked-out source tree. No remotes or credentials needed.

Run after staging changes. Use --archive for a git archive without .git.
Reports paths and rule names only. Pair with a redacted Gitleaks scan for publication.
"""
import argparse
import ast
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
MAX_BYTES = 40 * 1024**2
EXACT = {'.gitattributes', '.gitignore', 'CITATION.cff', 'LICENSE', 'README.md',
         'PROJECT.json', 'THIRD_PARTY_NOTICES.md', 'requirements.txt'}
ALLOWED = {
    'src': {'py', 'cpp', 'tmpl', 'css', 'html', 'js'},
    'data': {'json', 'tsv', 'npz', 'gz', 'png', 'otf', 'ttf', 'txt', 'md'},
    'docs': {'md', 'txt', 'py', 'json', 'tsv', 'srt'},
    'tools': {'py'},
    'sound': {'tsv'},
    'gallery': {'jpg'},
}
BINARY = {'.png', '.jpg', '.npz', '.otf', '.ttf', '.gz'}
PATTERNS = {
    'private key': rb'-----BEGIN (?:OPENSSH |EC |DSA |RSA |ENCRYPTED )?PRIVATE KEY-----',
    'API token': rb'\b(?:gh[oprsu]_[a-zA-Z0-9]{30,}|github_pat_[a-zA-Z0-9_]{30,}|'
                 rb'AKIA[A-Z0-9]{16}|AIza[\w-]{35}|sk-(?:proj-)?[a-zA-Z0-9_-]{24,})\b',
    'credential in URL': rb'(?i)\b(?:https?|ssh|ftp)://[^\s\'"/:@]+:[^\s\'"/@]+@',
    'signed link': rb'(?i)[?&](?:access_token|x-amz-signature|x-goog-signature|'
                   rb'api_key|secret|auth_token|password)=[^\s&\'"]{6,}',
    'secret assignment': rb'(?i)(?:api[_-]?key|access[_-]?token|secret[_-]?key|'
                         rb'password|authorization)\s*["\']?\s*[:=]\s*["\']?'
                         rb'(?:bearer\s+)?[a-z0-9+/_.=-]{12,}',
    'private build path': rb'(?:/roo[t]/|/User[s]/[^/]+/|[A-Za-z]:\\Users\\[^\\]+\\|file:///(?:home|root|Users)/)',
}
SENSITIVE = re.compile(r'(?i)(^|/)(?:\.env.*|id_rsa.*|\.git-credentials|credentials.*|'
                       r'secrets.*|\.netrc|\.npmrc|\.ssh|__pycache__|.*\.(?:bak|tmp|log|key|pem))($|/)')


def run(*args):
    return subprocess.check_output(args, cwd=ROOT)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def matches(data):
    return [name for name, pattern in PATTERNS.items() if re.search(pattern, data)]


def tracked(archive):
    if archive:
        return [p for p in ROOT.rglob('*') if p.is_file() or p.is_symlink()]
    rows = run('git', 'ls-files', '--stage', '-z').split(b'\0')
    files = []
    for row in filter(bool, rows):
        meta, name = row.split(b'\t', 1)
        mode, _, stage = meta.split()
        require(mode in (b'100644', b'100755') and stage == b'0',
                'Unexpected Git entry or conflict')
        files.append(ROOT / name.decode('utf-8'))
    require(not run('git', 'diff', '--name-only', '-z'), 'Unstaged edits. Stage the intended changes first.')
    require(not run('git', 'ls-files', '--others', '--exclude-standard', '-z'),
            'Untracked public files. Inspect git status.')
    run('git', 'diff', '--cached', '--check')
    for name in ['work/test.txt', 'release/CUGB-Tour.mp4', 'dist/SHA256SUMS',
                 'data/audio/Score.wav', 'data/local.blend', 'src/.env',
                 'tools/__pycache__/file.pyc', 'docs/test.pem', 'build/test.png']:
        run('git', 'check-ignore', '--quiet', '--no-index', name)
    return files


def check_links(path, text, known):
    # Only links inside the source checkout. Skip code samples and web links.
    for rel in re.findall(r'\]\(([^)\s]+)\)', re.sub(r'(?ms)^([`~]{3})[^\n]*\n.*?^\1[ \t]*$', '', text)):
        url = urlsplit(rel)
        if url.scheme or not url.path or url.netloc:
            continue
        dest = (path.parent / unquote(url.path)).resolve()
        require(dest in known, f'Broken link in {path.relative_to(ROOT)} to {url.path}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', action='store_true')
    parser.add_argument('--release', type=Path, help='Also check identical source/data and release validation records')
    args = parser.parse_args()
    paths = tracked(args.archive)
    known = set(paths) | {d for p in paths for d in p.parents if d.is_relative_to(ROOT)}
    seen, issues, total = set(), [], 0
    require(all(ROOT/k in known for k in EXACT), 'Missing project file')
    for path in sorted(paths):
        rel = path.relative_to(ROOT)
        name = rel.as_posix()
        require(not path.is_symlink() and path.is_file() and path.resolve() == path,
                f'Expected a regular file at {name}')
        require(name in EXACT or path.suffix[1:] in ALLOWED.get(rel.parts[0], ()),
                f'Unexpected file {name}')
        require(not SENSITIVE.search(name), f'Private or temporary path {name}')
        require(name.casefold() not in seen, f'Case collision at {name}')
        seen.add(name.casefold())
        size = path.stat().st_size
        require(size <= MAX_BYTES, f'Large file belongs in a release asset {name}')
        total += size
        if args.release and (rel.parts[0] in ('src', 'docs', 'data', 'sound') or
                             name in ('LICENSE', 'PROJECT.json', 'THIRD_PARTY_NOTICES.md', 'requirements.txt')):
            if name != 'docs/assets.json' and (path.suffix != '.md' or name in ('docs/DATA.md', 'THIRD_PARTY_NOTICES.md')):
                other = args.release / rel
                require(other.is_file() and path.read_bytes() == other.read_bytes(), f'Different source file {name}')
        if path.suffix in BINARY:
            continue
        data = path.read_bytes()
        text = data.decode('utf-8')
        issues.extend(f'{name} ({rule})' for rule in matches(data))
        if path.suffix == '.py':
            ast.parse(text, filename=name)
        if path.suffix == '.json':
            json.loads(text)
        if path.suffix == '.md':
            check_links(path, text, known)
    require(not issues, 'Review potential secrets or local paths in ' + ', '.join(issues[:12]))
    project = json.loads((ROOT / 'PROJECT.json').read_bytes())
    require(project['author'] == 'Miical' and project['license'] == 'LicenseRef-MITNC-1.0', 'Project identity')
    for path in ('README.md', 'LICENSE', 'CITATION.cff', 'THIRD_PARTY_NOTICES.md', 'docs/AUDIT.md'):
        require(project['author'] in (ROOT / path).read_text(encoding='utf-8'), f'Credit missing in {path}')
    if args.release:
        sums = args.release / 'SHA256SUMS'
        index = json.loads((ROOT / 'docs/assets.json').read_bytes())
        require(sha256(sums.read_bytes()).hexdigest() == index['manifest_sha256'], 'Delivery inventory mismatch')
    run(sys.executable, '-I', '-B', 'docs/references/catalog.py', '--verify-src')
    print(f"Source checks passed for {len(paths)} files and {total:,} bytes")


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
