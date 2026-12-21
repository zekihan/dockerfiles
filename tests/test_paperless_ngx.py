"""paperless-ngx extends upstream Paperless-ngx without changing it: only files are added."""
import json
from pathlib import Path
import re
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
IMAGE = ROOT / 'paperless-ngx'
PINNED = r'[a-z0-9./_-]+:[A-Za-z0-9._-]+@sha256:[0-9a-f]{64}'


class PaperlessNgxTests(unittest.TestCase):
    def setUp(self):
        self.dockerfile = (IMAGE / 'Dockerfile').read_text()

    def test_base_is_pinned_and_matches_declared_version(self):
        bases = re.findall(r'(?m)^FROM (?:--platform=\S+ )?(\S+)', self.dockerfile)
        self.assertEqual(len(bases), 1)
        self.assertRegex(bases[0], '^' + PINNED + '$')
        config = json.loads(subprocess.check_output(['yq', '-o=json', '.', str(IMAGE / 'config.yaml')]))
        self.assertTrue(bases[0].startswith(f'ghcr.io/paperless-ngx/paperless-ngx:{config["version"]}@'))
        self.assertIsInstance(config['revision'], int)
        self.assertGreater(config['revision'], 0)
        self.assertEqual(config['arch'], 'linux/amd64,linux/arm64')
        self.assertIn('# renovate: depName=ghcr.io/paperless-ngx/paperless-ngx datasource=docker',
                      (IMAGE / 'config.yaml').read_text())

    def test_only_checksummed_files_are_added(self):
        # No RUN keeps arm64 cross-builds free of emulation; no ENTRYPOINT/CMD/USER/ENV
        # keeps the upstream s6 init and its root-or-non-root detection in charge.
        self.assertNotRegex(self.dockerfile, r'(?m)^(RUN|ENTRYPOINT|CMD|USER|ENV)\b')
        adds = re.findall(r'(?m)^ADD (.*)$', self.dockerfile)
        self.assertEqual(len(adds), 1)
        self.assertRegex(adds[0], r'--checksum=sha256:[0-9a-f]{64}\b')
        self.assertIn('tessdata_fast/4.1.0/tur.traineddata', self.dockerfile)

    def test_labels_and_notices(self):
        for label in ('authors', 'vendor', 'licenses', 'source', 'title', 'description'):
            self.assertIn(f'org.opencontainers.image.{label}=', self.dockerfile)
        notices = {p.name for p in (IMAGE / 'licenses').iterdir()}
        self.assertTrue({'NOTICE.md', 'paperless-ngx-LICENSE', 'tessdata_fast-LICENSE',
                         'AGPL-3.0-only.txt'} <= notices)
        self.assertIn('COPY licenses/ /usr/share/licenses/dockerfiles/', self.dockerfile)


if __name__ == '__main__':
    unittest.main()
