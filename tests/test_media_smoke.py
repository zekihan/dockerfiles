"""Run only the Alpine package checks with a synthetic apk command."""
import shlex
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

APK = r'''
apk() {
    case "$1" in
        info)
            if [ -n "$VERSION" ]; then
                printf '%s-%s\n' "$3" "$VERSION"
            fi
            return "$INFO_STATUS" ;;
        version)
            test -n "$3" || return 1
            printf '%s\n' "$COMPARISON"
            return "$COMPARE_STATUS" ;;
        *) exit 99 ;;
    esac
}
'''


class MediaSmokeTests(unittest.TestCase):
    def test_only_confirmed_package_versions_pass(self):
        for image in ('bazarr', 'sonarr'):
            smoke = (ROOT / image / 'smoke-test.sh').read_text()
            args = shlex.split(smoke.replace('\\\n', ''), comments=True)
            check = args[args.index('-ec') + 1]
            for comparison, version, info_status, compare_status, ok in (
                    ('=', '1.0-r0', 0, 0, True),
                    ('>', '1.1-r0', 0, 0, True),
                    ('<', '0.9-r0', 0, 0, False),
                    ('', '', 0, 0, False),
                    ('', '1.0-r0', 0, 1, False),
                    ('', '1.0-r0', 0, 0, False),
                    ('=', '1.0-r0', 1, 0, False)):
                with self.subTest(image=image, comparison=comparison, version=version,
                                  info_status=info_status, compare_status=compare_status):
                    result = subprocess.run(
                        ['sh', '-ec', APK + check], check=False, capture_output=True, text=True,
                        env={'VERSION': version, 'COMPARISON': comparison,
                             'INFO_STATUS': str(info_status), 'COMPARE_STATUS': str(compare_status)})
                    self.assertEqual(result.returncode == 0, ok, result.stderr)
