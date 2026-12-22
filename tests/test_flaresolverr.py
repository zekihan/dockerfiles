"""flaresolverr runs unchanged upstream code on pinned Debian and Chromium versions."""
import json
from pathlib import Path
import re
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
IMAGE = ROOT / 'flaresolverr'


class FlareSolverrTests(unittest.TestCase):
    def setUp(self):
        self.dockerfile = (IMAGE / 'Dockerfile').read_text()

    def test_bases_are_pinned_and_match_declared_version(self):
        bases = re.findall(r'(?m)^FROM (\S+)', self.dockerfile)
        self.assertEqual(len(bases), 3)
        for base in bases:
            self.assertRegex(base, r'^docker\.io/[a-z0-9./-]+:[A-Za-z0-9._-]+@sha256:[0-9a-f]{64}$')
        config = json.loads(subprocess.check_output(['yq', '-o=json', '.', str(IMAGE / 'config.yaml')]))
        self.assertTrue(bases[0].startswith(f'docker.io/flaresolverr/flaresolverr:v{config["version"]}@'))
        self.assertEqual(bases[1], bases[2])
        self.assertEqual(config['arch'], 'linux/amd64')

    def test_browser_and_driver_share_the_tracked_version(self):
        self.assertRegex(self.dockerfile,
                         r'# renovate: datasource=deb depName=chromium registryUrl=\S+trixie-security\S+\n'
                         r'ARG CHROMIUM_VERSION=\S+~deb13u\d+\n')
        for package in ('chromium', 'chromium-common', 'chromium-driver'):
            self.assertIn(f'"{package}=$CHROMIUM_VERSION"', self.dockerfile)

    def test_runs_unprivileged_with_notices(self):
        self.assertIn('\nUSER flaresolverr\n', self.dockerfile)
        self.assertIn('COPY licenses/ /usr/share/licenses/dockerfiles/', self.dockerfile)
        notices = {p.name for p in (IMAGE / 'licenses').iterdir()}
        self.assertEqual(notices, {'NOTICE.md', 'flaresolverr-LICENSE', 'AGPL-3.0-only.txt'})


if __name__ == '__main__':
    unittest.main()
