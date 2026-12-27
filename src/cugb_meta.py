"""Canonical project identity for Blender, compositing, and the two MP4 editions."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
PROJECT = json.loads((ROOT / 'PROJECT.json').read_text(encoding='utf-8'))
AUTHOR = PROJECT['author']
COPYRIGHT = f"© {PROJECT['year']} {AUTHOR}"

def credit(datablock):
    """Persist searchable properties without creating drivers or load handlers."""
    datablock['作者'] = AUTHOR
    datablock['author'] = AUTHOR
    datablock['project'] = PROJECT['name']
    datablock['version'] = PROJECT['version']
    datablock['original_work_license'] = PROJECT['license']
    datablock['third_party_terms'] = PROJECT['third_party_notices']

def mp4_tags(clean=False):
    title = PROJECT['title'] + ' | 中国地质大学（北京）学院路校区'
    if clean:
        title += ' · 纯画面'
    tags = dict(title=title, author=AUTHOR, artist=AUTHOR, copyright=COPYRIGHT,
                date=str(PROJECT['year']), project=PROJECT['name'],
                license=PROJECT['license'] + ' (original contributions)',
                comment='Third-party notices and data credits in THIRD_PARTY_NOTICES.md')
    return [word for k, v in tags.items() for word in ('-metadata', k+'='+v)]
