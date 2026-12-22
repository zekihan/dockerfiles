"""semaphore is upstream Semaphore UI minus the bundled Terraform tools."""
import json
from pathlib import Path
import re
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
IMAGE = ROOT / 'semaphore'


class SemaphoreTests(unittest.TestCase):
    def setUp(self):
        self.dockerfile = (IMAGE / 'Dockerfile').read_text()

    def test_base_is_pinned_and_matches_declared_version(self):
        bases = re.findall(r'(?m)^FROM (\S+)', self.dockerfile)
        self.assertEqual(len(bases), 1)
        config = json.loads(subprocess.check_output(['yq', '-o=json', '.', str(IMAGE / 'config.yaml')]))
        self.assertRegex(bases[0], '^' + re.escape(f'docker.io/semaphoreui/semaphore:v{config["version"]}')
                         + r'@sha256:[0-9a-f]{64}$')
        self.assertEqual(config['arch'], 'linux/amd64')

    def test_removes_the_tools_and_keeps_upstream_startup(self):
        self.assertIn('RUN rm /usr/local/bin/terraform /usr/local/bin/tofu /usr/local/bin/terragrunt\n',
                      self.dockerfile)
        self.assertEqual(re.findall(r'(?m)^USER (.*)$', self.dockerfile)[-1], '1001')
        self.assertNotRegex(self.dockerfile, r'(?m)^(ENTRYPOINT|CMD|ENV)\b')

    def test_notices(self):
        self.assertIn('COPY licenses/ /usr/share/licenses/dockerfiles/', self.dockerfile)
        notices = {p.name for p in (IMAGE / 'licenses').iterdir()}
        self.assertEqual(notices, {'NOTICE.md', 'semaphore-LICENSE', 'AGPL-3.0-only.txt'})


if __name__ == '__main__':
    unittest.main()
