#!/usr/bin/env python3
"""Build and verify CUGB release assets, or restore a complete offline directory.

Uses Python 3.10+ and the standard library. This tool never contacts a remote.
The expectation for downloaded assets comes from the local source checkout.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import sys
import tempfile
import unicodedata
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PROJECT = json.loads((ROOT / 'PROJECT.json').read_text(encoding='utf-8'))
INDEX = ROOT / 'docs' / 'assets.json'
CORE = tuple(PROJECT[k] for k in ('campus', 'collections', 'film', 'clean'))
KIT = 'CUGB-Resources.zip'
MANIFEST = 'SHA256SUMS'
ASSETS = CORE + (KIT,)
LIMIT = 2 * 1024**3
CHUNK = 4 * 1024**2


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def digest_stream(stream, output=None):
    h = hashlib.sha256()
    for block in iter(lambda: stream.read(CHUNK), b''):
        h.update(block)
        if output is not None:
            output.write(block)
    return h.hexdigest()


def digest(path):
    with path.open('rb') as fp:
        return digest_stream(fp)


def safe(name, seen):
    path = PurePosixPath(name)
    key = unicodedata.normalize('NFD', name).casefold()
    require(path.parts and not path.is_absolute() and path.as_posix() == name
            and '..' not in path.parts and key not in seen
            and not re.search(r'[\\:\x00-\x1f]', name)
            and all(not p.startswith('.') and not p.endswith((' ', '.'))
                    and not re.fullmatch(r'(?i)(con|nul|prn|aux|com\d|lpt\d)(\..*)?', p)
                    for p in path.parts), f'Unsafe or duplicate path {name!r}')
    seen.add(key)


def manifest(content):
    rows, seen = {}, set()
    for row in content.decode('utf-8').splitlines():
        sha, sep, name = row.partition('  ')
        require(sep and re.fullmatch('[0-9a-f]{64}', sha), 'Bad checksum record')
        safe(name, seen)
        rows[name] = sha
    return rows


def inventory(folder):
    rows = {}
    for path in sorted(folder.rglob('*')):
        require(not path.is_symlink(), f'Symlink in delivery {path.name}')
        if path.is_dir():
            continue
        name = path.relative_to(folder).as_posix()
        require(path.is_file() and path.stat().st_size > 0, f'Invalid file {name}')
        rows[name] = path
    return rows


def install(source, target, link):
    require(not target.exists() and not target.is_symlink(), f'Existing path {target}')
    if link:
        os.link(source, target)
    else:
        with source.open('rb') as src, target.open('xb') as dst:
            shutil.copyfileobj(src, dst, CHUNK)


def same_identity(v):
    for field in ('name', 'version', 'author', 'license'):
        require(v[field] == PROJECT[field], f'Project identity mismatch in {field}')


def pack(folder, target, link):
    files = inventory(folder)
    signed = files.pop(MANIFEST).read_bytes()
    expected = manifest(signed)
    require(files.keys() == expected.keys(), 'Files differ from the delivery inventory')
    same_identity(json.loads(files['PROJECT.json'].read_bytes()))
    for key in ('LICENSE', 'PROJECT.json', 'THIRD_PARTY_NOTICES.md'):
        require((ROOT / key).read_bytes() == files[key].read_bytes(), f'Different {key}')
    for name, path in files.items():
        require(expected[name] == digest(path), f'Changed file {name}')
    sizes = sum(path.stat().st_size for path in files.values())
    payload = dict((k, PROJECT[k]) for k in ('name', 'version', 'author', 'license'))
    payload.update(schema=1, files=len(files), bytes=sizes,
                   manifest_sha256=hashlib.sha256(signed).hexdigest(), assets={})
    # Fixed ZIP timestamps, permissions and ordering. Copy compressed media as is.
    with zipfile.ZipFile(target / KIT, 'x', allowZip64=False) as arc:
        for name in sorted([MANIFEST, *files]):
            if name in CORE:
                continue
            src = folder / name
            entry = zipfile.ZipInfo(name, (2026, 12, 27, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = (stat.S_IFREG | 0o644) << 16
            if src.suffix.lower() not in ('.jpg', '.png', '.gz', '.npz', '.pdf', '.blend'):
                entry.compress_type = zipfile.ZIP_DEFLATED
            with src.open('rb') as fp, arc.open(entry, 'w') as stream:
                shutil.copyfileobj(fp, stream, CHUNK)
    for name in CORE:
        install(files[name], target / name, link)
    for name in ASSETS:
        path = target / name
        n = path.stat().st_size
        require(0 < n < LIMIT, f'File exceeds the individual release asset limit {name}')
        payload['assets'][name] = dict(bytes=n, sha256=digest(path))
    text = json.dumps(payload, ensure_ascii=False, indent=2) + '\n'
    (target / INDEX.name).write_bytes(text.encode('utf-8'))
    lines = ''.join(f'{d["sha256"]}  {n}\n' for n, d in payload['assets'].items())
    (target / MANIFEST).write_bytes(lines.encode('utf-8'))
    verify(target, payload)
    return payload


def verify(assets, index, output=None, link=False):
    same_identity(index)
    require(index['schema'] == 1 and set(index['assets']) == set(ASSETS), 'Invalid inventory')
    for name, spec in index['assets'].items():
        path = assets / name
        require(not path.is_symlink() and path.is_file() and
                0 < path.stat().st_size == spec['bytes'] < LIMIT and
                digest(path) == spec['sha256'], f'Wrong or missing asset {name}')
    # A five-file download works on its own. If the optional sidecars were
    # supplied too, ensure they describe exactly this release.
    for name in (INDEX.name, MANIFEST):
        extra = assets / name
        if extra.is_symlink():
            raise ValueError(f'Expected an ordinary file for {name}')
        if not extra.exists():
            continue
        require(extra.is_file() and extra.stat().st_size < 1024**2, f'Invalid {name}')
        if name == INDEX.name:
            require(json.loads(extra.read_bytes()) == index, 'Download inventory differs from checkout')
        else:
            require(manifest(extra.read_bytes()) == {n: v['sha256'] for n, v in index['assets'].items()},
                    'Download checksums differ from checkout')
    # Check again against the release manifest. Read every ZIP entry and its CRC
    # even when the caller requests verification without extraction.
    with zipfile.ZipFile(assets / KIT) as arc:
        seen = set()
        for info in arc.infolist():
            safe(info.filename, seen)
            kind = stat.S_IFMT(info.external_attr >> 16)
            require(kind in (0, stat.S_IFREG) and info.file_size > 0 and
                    not info.is_dir() and info.filename not in CORE,
                    f'Unexpected archive entry {info.filename}')
        require(arc.getinfo(MANIFEST).file_size < 4*1024**2, 'Invalid manifest size')
        signed = arc.read(MANIFEST)
        require(hashlib.sha256(signed).hexdigest() == index['manifest_sha256'], 'Invalid release digest')
        expected = manifest(signed)
        require(set(arc.namelist()) | set(CORE) == {MANIFEST, *expected}
                and len(expected) == index['files'], 'Incomplete kit')
        size = sum(i.file_size for i in arc.infolist() if i.filename != MANIFEST)
        size += sum(index['assets'][name]['bytes'] for name in CORE)
        require(size == index['bytes'], 'Unpacked size differs')
        for name, sha in expected.items():
            if name in CORE:
                require(sha == index['assets'][name]['sha256'], f'Wrong master {name}')
                if output:
                    install(assets / name, output / name, link)
                continue
            with arc.open(name) as stream:
                if output:
                    dest = output / name
                    dest.parent.mkdir(exist_ok=True, parents=True)
                    with dest.open('xb') as sink:
                        got = digest_stream(stream, sink)
                else:
                    got = digest_stream(stream)
            require(got == sha, f'Checksum failed for {name}')
        if output:
            (output / MANIFEST).write_bytes(signed)
    print(f"Verified {len(ASSETS)} assets, {len(expected)} files and {size:,} payload bytes")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    tasks = parser.add_subparsers(dest='action', required=True)
    for action in ('pack', 'verify', 'restore'):
        sub = tasks.add_parser(action)
        if action != 'pack':
            sub.add_argument('--assets', type=Path, default=ROOT / 'dist')
        if action == 'pack':
            sub.add_argument('--release', type=Path, default=ROOT / 'release')
        if action != 'verify':
            sub.add_argument('--output', type=Path, default=ROOT / ('dist' if action == 'pack' else 'release'))
            sub.add_argument('--link-large', action='store_true',
                             help='Share the four large files by hard link for local tests. Treat both copies as read-only.')
    args = parser.parse_args()
    if args.action == 'verify':
        return verify(args.assets, json.loads(INDEX.read_bytes()))
    dest = args.output.absolute()
    require(not dest.exists() and not dest.is_symlink(), f'Use a new destination in place of {dest}')
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.cugb-', dir=dest.parent) as tmp:
        folder = Path(tmp) / 'verified'
        folder.mkdir()
        if args.action == 'pack':
            pack(args.release, folder, args.link_large)
        else:
            verify(args.assets, json.loads(INDEX.read_bytes()), folder, args.link_large)
        require(not dest.exists() and not dest.is_symlink(), 'Destination appeared during verification')
        folder.rename(dest)
    print(f'Created {dest}')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError, zipfile.BadZipFile, zipfile.LargeZipFile) as error:
        sys.exit(f'Release check failed — {error}')
