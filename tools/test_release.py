"""Small offline packaging tests. Run with python3 -B tools/test_release.py."""
import hashlib
import json
from pathlib import Path
import stat
import tempfile
import unittest
import zipfile
import release


class DistributionTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        root = Path(scratch.name)
        self.folder, self.assets, self.result = (root / name for name in ('original', 'packed', 'restored'))
        for path in (self.folder, self.assets, self.result):
            path.mkdir()
        files = {k: (release.ROOT / k).read_bytes()
                 for k in ('PROJECT.json', 'THIRD_PARTY_NOTICES.md', 'LICENSE')}
        files.update({k: ('fixture '+k).encode() for k in release.CORE})
        files['docs/学院路 路线.tsv'] = 'shot\t帧\n1\t1\n'.encode()
        lines = []
        for name, content in sorted(files.items()):
            f = self.folder / name
            f.parent.mkdir(exist_ok=True)
            f.write_bytes(content)
            lines.append(hashlib.sha256(content).hexdigest()+'  '+name+'\n')
        (self.folder / release.MANIFEST).write_bytes(''.join(lines).encode('utf-8'))
        self.index = release.pack(self.folder, self.assets, False)

    def test_round_trip(self):
        self.assertEqual(self.index, json.loads((self.assets / release.INDEX.name).read_bytes()))
        release.verify(self.assets, self.index, self.result)
        old = release.inventory(self.folder)
        new = release.inventory(self.result)
        self.assertEqual(set(old), set(new))
        for path in old:
            self.assertEqual(new[path].read_bytes(), old[path].read_bytes())
            self.assertFalse(new[path].samefile(old[path]))

    def test_corrupt_file(self):
        (self.assets / release.CORE[0]).write_bytes(b'incomplete')
        with self.assertRaises(ValueError):
            release.verify(self.assets, self.index, self.result)
        self.assertFalse(list(self.result.iterdir()))

    def test_just_five_downloads(self):
        (self.assets / release.INDEX.name).unlink()
        (self.assets / release.MANIFEST).unlink()
        release.verify(self.assets, self.index, self.result)
        self.assertEqual((self.folder / release.MANIFEST).read_bytes(),
                         (self.result / release.MANIFEST).read_bytes())

    def test_mismatched_download_list(self):
        (self.assets / release.INDEX.name).write_bytes(b'{}')
        with self.assertRaisesRegex(ValueError, 'inventory differs'):
            release.verify(self.assets, self.index, self.result)
        self.assertFalse(list(self.result.iterdir()))

    def test_incomplete_download_checksums(self):
        path = self.assets / release.MANIFEST
        path.write_bytes(path.read_bytes().splitlines(keepends=True)[0])
        with self.assertRaisesRegex(ValueError, 'checksums differ'):
            release.verify(self.assets, self.index, self.result)
        self.assertFalse(list(self.result.iterdir()))

    def test_repeatable_pack(self):
        second = release.pack(self.folder, self.result, False)
        self.assertEqual(second, self.index)
        for item in self.assets.iterdir():
            self.assertEqual(item.read_bytes(), (self.result / item.name).read_bytes())

    def test_linked_local_proof(self):
        release.verify(self.assets, self.index, self.result, link=True)
        for name in release.CORE:
            self.assertTrue((self.result / name).samefile(self.assets / name))
        self.assertFalse((self.result / 'LICENSE').samefile(self.folder / 'LICENSE'))

    def revise_archive(self, name, data):
        # Make the outer hash valid to exercise checks on the archive itself.
        (self.assets / release.INDEX.name).unlink()
        (self.assets / release.MANIFEST).unlink()
        kit = self.assets / release.KIT
        with zipfile.ZipFile(kit, 'a') as arc:
            arc.writestr(name, data)
        self.index['assets'][release.KIT].update(bytes=kit.stat().st_size, sha256=release.digest(kit))

    def test_reject_unlisted_resource(self):
        self.revise_archive('leftover.log', b'not approved')
        with self.assertRaisesRegex(ValueError, 'Incomplete kit'):
            release.verify(self.assets, self.index, self.result)
        self.assertFalse(list(self.result.iterdir()))

    def test_reject_link_entry(self):
        info = zipfile.ZipInfo('docs/alias')
        info.create_system = 3
        info.external_attr = (stat.S_IFLNK | 0o777) << 16
        self.revise_archive(info, b'LICENSE')
        with self.assertRaisesRegex(ValueError, 'Unexpected archive entry'):
            release.verify(self.assets, self.index, self.result)
        self.assertFalse(list(self.result.iterdir()))

    def test_unsafe_paths(self):
        for name in ('../outside', 'd/../f', '/rooted', 'C:/path', 'd\\f', 'd//f',
                     '.env', 'd/aux.txt', 'd/link.', 'd/./file', 'x\nx'):
            with self.subTest(name=name), self.assertRaises(ValueError):
                release.safe(name, set())
        seen = set()
        release.safe('Unit/File', seen)
        with self.assertRaises(ValueError):
            release.safe('unit/file', seen)
        release.safe('docs/caf\u00e9.txt', seen)
        with self.assertRaises(ValueError):
            release.safe('docs/cafe\u0301.txt', seen)

    def test_wrong_version(self):
        self.index['version'] = '0.0.0'
        with self.assertRaises(ValueError):
            release.verify(self.assets, self.index)

    def test_existing_output(self):
        source = self.folder / 'LICENSE'
        target = self.result / 'LICENSE'
        target.write_bytes(b'untouched')
        with self.assertRaises(ValueError):
            release.install(source, target, False)
        self.assertEqual(target.read_bytes(), b'untouched')


if __name__ == '__main__':
    unittest.main()
