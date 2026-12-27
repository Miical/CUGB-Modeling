"""Check both Miical credits, metadata, Blender readbacks and the distribution notes.

The receipt binds four Blender readbacks to the saved projects, and two title
measurements to each film. With --probe it also reads the actual MP4 tags and
the AAC packet digest. No Blender project or movie is written by this script.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
VER = ROOT / 'docs/verification'
sys.path.insert(0, str(ROOT / 'src'))
from cugb_meta import AUTHOR, PROJECT, COPYRIGHT, mp4_tags


def require(result, what):
    if not result:
        raise ValueError(what)


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as fp:
        for chunk in iter(lambda: fp.read(4*1024**2), b''):
            h.update(chunk)
    return h.hexdigest()


def rows(path):
    with path.open(encoding='utf-8', newline='') as fp:
        table = csv.reader(fp, delimiter='\t')
        next(table)
        return list(table)


def probe(path, clean):
    tags = json.loads(subprocess.check_output([
        'ffprobe', '-v', 'error', '-show_entries', 'format_tags', '-of', 'json', str(path)
    ]))['format']['tags']
    expected = dict(tag.split('=', 1) for tag in mp4_tags(clean)[1::2])
    require(all(tags.get(k) == v for k, v in expected.items()), f'Container credit in {path.name}')
    return {k: tags[k] for k in expected}


def aac(path):
    data = subprocess.check_output([
        'ffmpeg', '-v', 'error', '-xerror', '-nostdin', '-i', str(path),
        '-map', '0:a:0', '-c', 'copy', '-f', 'hash', '-hash', 'sha256', '-'
    ])
    return data.decode('ascii').strip().split('=', 1)[1]


def ink(path):
    entries = rows(path)
    result = {}
    require(len(entries) == 787, 'Title measurement count')
    for name, (lo, hi) in zip(('片头作者', '片尾作者'), ((207, 280), (5762, 5874))):
        group = [r for r in entries if r[1] == name]
        require([int(r[0]) for r in group] == list(range(lo, hi+1)), name)
        diff = min(float(r[4]) for r in group)
        gap = min(float(r[5]) for r in group)
        require(diff > 45 and gap > 12, f'Credit contrast in {name}')
        result[name] = dict(first=lo, last=hi, frames=len(group),
                            min_mean_gap=diff, min_p10_p90_gap=gap)
    return result


def read_credit(folder, pathname):
    path = folder / (Path(pathname).stem + '.json')
    return json.loads(path.read_bytes())


def measure(properties, prior):
    """Record on-disk evidence and compare the retained shots with the approved cut."""
    result = dict(author=AUTHOR, license=PROJECT['license'], projects={}, movies={})
    for key in ('campus', 'edit', 'collections', 'views'):
        filename = PROJECT[key]
        record = read_credit(properties, filename)
        record['sha256'] = sha(ROOT / filename)
        result['projects'][key] = record
    for kind, filename, table in (('main', PROJECT['film'], 'ink.tsv'),
                                  ('clean', PROJECT['clean'], 'clean-ink.tsv')):
        path = ROOT / filename
        item = dict(file=filename, sha256=sha(path), tags=probe(path, kind == 'clean'),
                    ink=ink(VER/table), ink_sha256=sha(VER/table))
        if prior:
            old, new = (rows(d/'docs/verification'/(kind+'.tsv')) for d in (prior, ROOT))
            require(len(old) == len(new) == 67, 'Shot count')
            delta = []
            for i, (q, r) in enumerate(zip(old, new), 1):
                require(q[:5] == r[:5] and q[5] == q[6] and r[5] == r[6], f'Decode {i}')
                if q[5] != r[5]:
                    delta.append(i)
                else:
                    require(q[-1] == r[-1], f'Reused clip hash {i}')
            require(delta == [4, 67], 'Unintended picture change')
            item['compared_with'] = dict(film=sha(prior/filename), different_shots=delta,
                                         unchanged_frames=sum(int(r[3]) for i, r in enumerate(new, 1) if i not in delta))
        result['movies'][kind] = item
    result['aac_sha256'] = aac(ROOT / PROJECT['film'])
    if prior:
        require(result['aac_sha256'] == aac(prior / PROJECT['film']), 'Changed AAC packets')
        result['unchanged_aac'] = True
    return result


def verify(result, check_streams=False, checksum=sha):
    require(AUTHOR == 'Miical' and PROJECT['license'] == 'LicenseRef-MITNC-1.0',
            'Wrong project identity')
    require(result['author'] == AUTHOR and result['license'] == PROJECT['license'], 'Credit record')
    require(PROJECT['credits'] == [
        dict(shot=4, full_opacity_frames=[207, 280], graphic='data/title.png'),
        dict(shot=67, full_opacity_frames=[5762, 5874], graphic='data/credits.png')
    ], 'Credit graphics or timing')
    require('Copyright (c) 2026 '+AUTHOR in (ROOT/'LICENSE').read_text(encoding='utf8'), 'License holder')
    for name in ('README.md', 'THIRD_PARTY_NOTICES.md', 'docs/AUDIT.md', 'docs/DATA.md',
                 'docs/POST.md', 'docs/REBUILD.md', 'docs/verification/guide.txt'):
        require(AUTHOR in (ROOT/name).read_text(encoding='utf8'), f'Author in {name}')
    for name in ('index.html', 'docs/frames.html', 'docs/atlas/index.html', 'docs/blocks/index.html',
                 'docs/cuts.html', 'docs/light.html', 'docs/projection/index.html'):
        require(f'<meta name="author" content="{AUTHOR}">' in (ROOT/name).read_text(encoding='utf8'),
                f'HTML author in {name}')
    require(json.loads((VER/'book.json').read_bytes())['author'] == AUTHOR, 'PDF byline')
    by_key = result['projects']
    for kind in ('campus', 'collections', 'views', 'edit'):
        item = by_key[kind]
        require(item['author'] == AUTHOR and item['path'] == PROJECT[kind] and
                item['license'] == PROJECT['license'] and item['version'] == PROJECT['version']
                and item['sha256'] == checksum(ROOT / PROJECT[kind]), f'Saved project {kind}')
    require(len(by_key['campus']['scenes']) == 3 and len(by_key['edit']['scenes']) == 1
            and by_key['collections']['assets'] == 90 and by_key['views']['cameras'] == 19,
            'Blender property counts')
    for kind, name, table in (('main', PROJECT['film'], 'ink.tsv'), ('clean', PROJECT['clean'], 'clean-ink.tsv')):
        movie = ROOT / name
        entry = result['movies'][kind]
        require(entry['sha256'] == checksum(movie) and entry['file'] == name, 'Movie reference')
        tags = entry['tags']
        require(tags['author'] == tags['artist'] == AUTHOR and tags['copyright'] == COPYRIGHT
                and tags['project'] == PROJECT['name'] and PROJECT['license'] in tags['license'],
                f'Author fields {kind}')
        require(entry['ink_sha256'] == checksum(VER/table) and entry['ink'] == ink(VER/table),
                f'Credit measurement {kind}')
        if 'compared_with' in entry:
            old = entry['compared_with']
            require(old['different_shots'] == [4, 67] and old['unchanged_frames'] == 5500 and
                    result['unchanged_aac'], 'Retained picture and audio')
        if check_streams:
            require(tags == probe(movie, kind == 'clean'), f'Actual tags {kind}')
    if check_streams:
        require(aac(ROOT / PROJECT['film']) == result['aac_sha256'], 'Audio payload')
    print('CREDITS', AUTHOR, '3 scenes, edit, 90 collections, 19 cameras, 187 frames per film')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--probe', action='store_true')
    parser.add_argument('--properties', type=Path, help='Folder containing fresh authorship.py reports')
    parser.add_argument('--prior', type=Path, help='Prior, already verified delivery with shot-level checksums')
    parser.add_argument('--out', type=Path, help='New receipt, when using --properties')
    args = parser.parse_args()
    if args.properties:
        if not args.out:
            parser.error('--properties requires --out')
        data = measure(args.properties, args.prior)
    else:
        if args.prior or args.out:
            parser.error('--prior and --out require --properties')
        data = json.loads((VER/'credits.json').read_bytes())
    verify(data, args.probe)
    if args.out:
        args.out.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
