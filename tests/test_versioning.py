"""Every image config states its versioning profile and matches it."""
import re
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def valid_upstream_release(config):
    version = config.get('version')
    revision = config.get('revision')
    if not isinstance(version, str) or type(revision) is not int or revision <= 0:
        return False
    tag = f'{version}-r{revision}'
    return re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.-]{0,127}', tag) is not None


class VersioningTests(unittest.TestCase):
    def test_sonarr_release_and_notice_match_the_base_image(self):
        image = ROOT / 'sonarr'
        dockerfile = (image / 'Dockerfile').read_text()
        base = re.search(r'(?m)^FROM ghcr\.io/home-operations/sonarr:([^@\s]+)@sha256:[0-9a-f]{64}$',
                         dockerfile)
        self.assertIsNotNone(base)
        version = base.group(1)
        with self.subTest(file='config.yaml'):
            self.assertEqual(yaml.safe_load((image / 'config.yaml').read_text())['version'], version)
        with self.subTest(file='NOTICE.md'):
            self.assertIn(f'https://github.com/Sonarr/Sonarr/tree/v{version}.\n',
                          (image / 'licenses/NOTICE.md').read_text())

    def test_each_image_declares_a_consistent_profile(self):
        configs = sorted(ROOT.glob('*/config.yaml'))
        self.assertTrue(configs)
        for path in configs:
            with self.subTest(image=path.parent.name):
                config = yaml.safe_load(path.read_text())
                self.assertIn(config.get('versioning'), ('upstream', 'own'))
                if config['versioning'] == 'upstream':
                    self.assertTrue(valid_upstream_release(config),
                                    'expected a valid version-rN tag with a positive integer revision')
                else:
                    self.assertNotIn('revision', config)
                    self.assertRegex(str(config['version']), r'^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$')

    def test_invalid_upstream_releases(self):
        for fields in ('revision: 1', 'version: ""\nrevision: 1', 'version: "1 2"\nrevision: 1',
                       'version: 1.2.3\nrevision: true', 'version: 1.2.3\nrevision: 0',
                       'version: 1.2.3', 'version: ' + 'a' * 126 + '\nrevision: 1'):
            with self.subTest(fields=fields):
                config = yaml.safe_load('versioning: upstream\n' + fields)
                self.assertFalse(valid_upstream_release(config))


if __name__ == '__main__':
    unittest.main()
