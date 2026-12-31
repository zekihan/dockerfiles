"""Check package constraints and ensure failed checks stop the smoke test."""
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Stop at the service launch so the smoke test never needs a Docker daemon.
RUN = r'''
docker() {
    if [[ $1 == run && $2 == -d ]]; then
        echo launch >&2
        return 42
    fi
    printf '%s\n' "$@"
    return "$CHECK_STATUS"
}
source "$0"
'''


class MediaSmokeTests(unittest.TestCase):
    def test_only_confirmed_package_versions_pass(self):
        for image, constraint in (('bazarr', 'glib>=2.88.4-r1'),
                                  ('sonarr', 'brotli-libs>=1.2.1-r0')):
            smoke = ROOT / image / 'smoke-test.sh'
            check = ['run', '--rm', '--network', 'none', '--entrypoint', '/sbin/apk',
                     'test-image', 'info', '--installed', constraint]
            for status in (0, 1, 125):
                with self.subTest(image=image, status=status):
                    result = subprocess.run(
                        ['bash', '-c', RUN, str(smoke), 'test-image'],
                        check=False, capture_output=True, text=True,
                        env={'CHECK_STATUS': str(status)})
                    self.assertEqual(result.stdout.splitlines(), check)
                    self.assertEqual(result.stderr.strip(), '' if status else 'launch')
                    self.assertEqual(result.returncode, status or 42, result.stderr)
