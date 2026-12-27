"""Publish Blender stills without the workstation's File text field.

The original render and the distributed PNG differ in a single metadata
chunk. All other chunks, including every compressed IDAT, must be identical.
Uses only the standard library. Run from a copy with the originals present
and select new, separate output paths when preparing another edition.
"""
import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path
import struct
import zlib

ROOT = Path(__file__).resolve().parents[2]
AUTHOR = json.loads((ROOT / 'PROJECT.json').read_bytes())['author']
RECORD = ROOT / 'docs/verification/still-metadata.tsv'
HEADER = b'\x89PNG\r\n\x1a\n'
COLUMNS = ['png', 'render_sha256', 'public_sha256', 'unchanged_chunks_sha256', 'idat_sha256', 'author']


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return sha256(data).hexdigest()


def packets(buf):
    require(buf[:8] == HEADER, 'Bad PNG signature')
    pos = 8
    while pos + 12 <= len(buf):
        n, kind = struct.unpack_from('>I4s', buf, pos)
        end = pos + n + 12
        require(end <= len(buf), 'Truncated PNG')
        crc = struct.unpack_from('>I', buf, end - 4)[0]
        require(crc == zlib.crc32(buf[pos+4:end-4]), 'Bad PNG checksum')
        yield kind, buf[pos+8:end-4], buf[pos:end]
        pos = end
        if kind == b'IEND':
            break
    require(pos == len(buf) and buf[-8:-4] == b'IEND', 'Unexpected PNG trailer')


def signature(buf, public):
    joint = sha256(HEADER)
    pixels = sha256()
    names = []
    for kind, value, raw in packets(buf):
        if kind == b'tEXt' and value.startswith((b'Author\0', b'File\0')):
            names.append(value)
        else:
            joint.update(raw)
        if kind == b'IDAT':
            pixels.update(value)
    if public:
        require(names == [b'Author\0'+AUTHOR.encode('latin-1')], 'Unexpected PNG author or path')
    else:
        require(len(names) == 1 and names[0].startswith(b'File\0'), 'Expected Blender File field')
    require(pixels.digest() != sha256(b'').digest(), 'Missing PNG image data')
    return joint.hexdigest(), pixels.hexdigest()


def publish(buf):
    before = signature(buf, False)
    field = b'tEXtAuthor\0'+AUTHOR.encode('latin-1')
    replacement = struct.pack('>I', len(field)-4) + field + struct.pack('>I', zlib.crc32(field))
    content = HEADER + b''.join(replacement if kind == b'tEXt' and data.startswith(b'File\0') else raw
                                for kind, data, raw in packets(buf))
    require(signature(content, True) == before, 'Unexpected changes to PNG chunks')
    return content, before


def prepare(source, dest, record):
    files = sorted(source.glob('*.png'))
    require(files and not dest.exists() and not record.exists(), 'Use unmodified input and fresh destinations')
    dest.mkdir(parents=True)
    record.parent.mkdir(exist_ok=True, parents=True)
    with record.open('x', encoding='utf8', newline='') as handle:
        writer = csv.writer(handle, delimiter='\t', lineterminator='\n')
        writer.writerow(COLUMNS)
        for f in files:
            original = f.read_bytes()
            public, markers = publish(original)
            (dest/f.name).write_bytes(public)
            writer.writerow([f.name, sha(original), sha(public), *markers, AUTHOR])
    return verify(dest, record, source)


def verify(dest=ROOT/'stills', record=RECORD, source=None):
    with record.open(encoding='utf8', newline='') as handle:
        reader = csv.reader(handle, delimiter='\t')
        require(next(reader) == COLUMNS, 'PNG table version')
        rows = list(reader)
    require(rows and sorted(p.name for p in dest.glob('*.png')) == [r[0] for r in rows],
            'Different still inventory')
    result = {}
    for name, initial, final, chunks, pixels, credit in rows:
        data = (dest/name).read_bytes()
        require(credit == AUTHOR and sha(data) == final and len(bytes.fromhex(initial)) == 32, name)
        require(signature(data, True) == (chunks, pixels), name)
        if source is not None:
            raw = (source/name).read_bytes()
            require(initial == sha(raw) and publish(raw)[0] == data, 'Render mismatch '+name)
        result[name] = initial
    print('PNG metadata and image chunks verified', len(result), AUTHOR, 'originals supplied', source is not None)
    return result


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--prepare', nargs=3, type=Path, metavar=('ORIGINALS', 'OUTPUT', 'TABLE'))
    p.add_argument('--originals', type=Path)
    args = p.parse_args()
    if args.prepare:
        prepare(*args.prepare)
    else:
        verify(source=args.originals)
