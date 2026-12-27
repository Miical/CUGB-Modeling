"""Inspect the eight visible glyphs separately, including the two dots in Miical.

Use --write build/byline.json to measure both MP4s. This mode needs Pillow,
NumPy and FFmpeg. With --plates-only just inspect the two source overlays.
Without arguments the published evidence is checked with the standard library.
Frame numbers are inclusive and start at one. Values are 8-bit video Y codes.
"""
import argparse
import json
from pathlib import Path
import subprocess

from credit_check import AUTHOR, PROJECT, ROOT, VER, require, sha

FONT = 'data/fonts/NotoSansCJKsc-Medium.otf'
TEXT = '作者' + AUTHOR
# Left edge, Latin baseline, first/last frame, fade-in start, hold, fade-out end.
LAYOUT = {
    'title': (107, 279, 170, 332, 177, 207, 280, 309),
    'credits': (1640, 868, 5664, 5874, 5736, 5762, 5874, None),
}
W, H = 204, 44


def regions(name):
    import numpy as np
    from PIL import Image, ImageFilter

    x, y = LAYOUT[name][:2]
    left, top = x - 10, y - 33
    crop = (left, top, left + W, top + H)
    with Image.open(ROOT / 'data' / (name + '.png')) as art:
        require(art.size == (3840, 2160) and art.mode == 'RGBA', 'Overlay size or mode')
        tile = art.crop(tuple(z*2 for z in crop)).resize((W, H), getattr(Image, 'Resampling', Image).BOX)
    data = np.asarray(tile)
    rgb, alpha = data[:, :, :3], data[:, :, 3]
    ink = (rgb.min(2) > 176) & (alpha > 205)
    covered = (rgb.mean(2) > 65) & (alpha > 32)

    def expand(a, k):
        return np.asarray(Image.fromarray(a.astype('uint8')).filter(ImageFilter.MaxFilter(k))) > 0

    edges = np.flatnonzero(np.diff(np.pad(ink.any(0).astype(int), 1))).reshape(-1, 2)
    require(len(edges) == len(TEXT), 'Expected two Chinese characters and six Latin letters')
    glyphs = []
    for n, (lo, hi) in enumerate(edges):
        mark = ink.copy()
        mark[:, :lo] = mark[:, hi:] = False
        ring = expand(mark, 17) & ~expand(covered, 5)
        rows = np.flatnonzero(mark.any(1))
        dot = None
        if TEXT[n] == 'i':
            spans = np.flatnonzero(np.diff(np.pad(mark.any(1).astype(int), 1))).reshape(-1, 2)
            require(len(spans) == 2, 'Letter i must include its dot')
            dot = mark.copy()
            dot[spans[0, 1]:] = False
            require(dot.sum() >= 4, 'Dot lost on downsampling')
        require(mark.sum() >= 35 and ring.sum() >= 65, 'Insufficient samples for ' + TEXT[n])
        glyphs.append((mark, ring, dot, [int(lo+left), int(rows[0]+top), int(hi+left), int(rows[-1]+top+1)]))
    return crop, glyphs


def measure(movie, name, crop, glyphs):
    import numpy as np

    _, _, first, last, intro, start, end, outro = LAYOUT[name]
    n = last - first + 1
    out = subprocess.check_output([
        'ffmpeg', '-v', 'error', '-xerror', '-nostdin', '-threads', '3',
        '-ss', str((first-1)/24), '-i', str(movie), '-frames:v', str(n),
        '-map', '0:v:0', '-an', '-filter_threads', '1', '-vf',
        f'extractplanes=y,crop={W}:{H}:{crop[0]}:{crop[1]}', '-pix_fmt', 'gray',
        '-vsync', '0', '-f', 'rawvideo', '-'])
    frames = np.frombuffer(out, dtype=np.uint8).reshape(n, H, W)
    samples, levels = [], []
    for i, (mark, ring, dot, bounds) in enumerate(glyphs):
        bg = frames[:, ring].mean(1)
        contrast = frames[:, mark].mean(1) - bg
        levels.append(contrast)
        hold = contrast[start-first:end-first+1]
        g = dict(glyph=TEXT[i], box=bounds, minimum=round(float(hold.min()), 2),
                 weakest_frame=int(hold.argmin()) + start)
        if dot is not None:
            dots = (frames[:, dot].mean(1) - bg)[start-first:end-first+1]
            g['dot_minimum'] = round(float(dots.min()), 2)
        samples.append(g)
    y = np.mean(levels, axis=0)
    def ramp(a, b):
        return [round(float(t), 2) for t in y[a-first:b-first+1]]
    return dict(frames=n, hold_frames=end-start+1, characters=samples,
                fade_in=ramp(intro, start), fade_out=ramp(end, outro) if outro else [])


def verify(receipt, digest=sha):
    require(receipt['author'] == AUTHOR and receipt['font_sha256'] == digest(ROOT / FONT), 'Byline font')
    require(receipt['source_sha256'] == digest(ROOT / 'src/credits.py'), 'Title source')
    for name, (_, _, first, last, intro, start, end, outro) in LAYOUT.items():
        panel = receipt[name]
        require(panel['art_sha256'] == digest(ROOT / 'data' / (name+'.png')), name)
        for kind in ('film', 'clean'):
            shot = panel[kind]
            require(shot['movie_sha256'] == digest(ROOT / PROJECT[kind]), 'Byline movie')
            require(shot['frames'] == last-first+1 and shot['hold_frames'] == end-start+1, 'Hold')
            glyphs = shot['characters']
            require(''.join(g['glyph'] for g in glyphs) == TEXT, 'Byline order')
            for g in glyphs:
                require(g['minimum'] > 35 and start <= g['weakest_frame'] <= end, 'Faint glyph')
                if g['glyph'] == 'i':
                    require(g['dot_minimum'] > 20, 'Faint dot')
            a, b = shot['fade_in'], shot['fade_out']
            require(len(a) == start-intro+1 and a[-1]-a[0] > 35, 'Missing fade in')
            if outro:
                require(len(b) == outro-end+1 and b[0]-b[-1] > 35, 'Missing fade out')
            else:
                require(not b, 'Ending should hold through final frame')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    action = p.add_mutually_exclusive_group()
    action.add_argument('--write', type=Path)
    action.add_argument('--plates-only', action='store_true')
    args = p.parse_args()
    if not (args.write or args.plates_only):
        verify(json.loads((VER / 'byline.json').read_bytes()))
        print('Verified glyph receipt and both movie hashes')
        return
    result = dict(author=AUTHOR, font=FONT, font_sha256=sha(ROOT/FONT),
                  source_sha256=sha(ROOT/'src/credits.py'))
    for name in LAYOUT:
        crop, glyphs = regions(name)
        print(name, TEXT, [z[3] for z in glyphs])
        if args.plates_only:
            continue
        panel = result[name] = dict(art_sha256=sha(ROOT/'data'/(name+'.png')))
        for kind in ('film', 'clean'):
            movie = ROOT / PROJECT[kind]
            entry = panel[kind] = measure(movie, name, crop, glyphs)
            entry['movie_sha256'] = sha(movie)
            print(name, kind, 'minimum gaps', [q['minimum'] for q in entry['characters']])
    if args.write:
        verify(result)
        args.write.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
