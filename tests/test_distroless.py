import json
import shlex
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path

DOCKERFILE = Path(__file__).resolve().parents[1] / 'distroless' / 'Dockerfile'


class DistrolessTests(unittest.TestCase):
    def test_child_image_can_supply_just_an_exec_form_cmd(self):
        final = DOCKERFILE.read_text().split('FROM scratch', 1)[1]
        entrypoint = []
        for line in final.splitlines():
            if line.startswith('ENTRYPOINT '):
                entrypoint = json.loads(line.removeprefix('ENTRYPOINT '))
        cmd = ['/app', '--help']
        self.assertEqual(entrypoint + cmd, cmd)

    def test_copy_step_requires_every_source(self):
        instructions = DOCKERFILE.read_text().replace('\\\n', '').splitlines()
        copy = next(line.removeprefix('RUN ') for line in instructions if line.startswith('RUN cp -R '))
        paths = ('usr/share/ca-certificates', 'etc/ssl/certs', 'usr/share/zoneinfo')
        for missing in (None, *paths):
            with self.subTest(missing=missing), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                for path in paths:
                    (root / 'tmp/distroless' / path).mkdir(parents=True)
                    if path != missing:
                        (root / path).mkdir(parents=True)
                        (root / path / 'fixture').write_text('fixture')
                result = subprocess.run(['sh', '-c', copy.replace(' /', ' ./')], cwd=root,
                                        check=False, capture_output=True, text=True)
                if missing:
                    self.assertNotEqual(result.returncode, 0, result.stderr)
                else:
                    self.assertEqual(result.returncode, 0, result.stderr)
                    for path in paths:
                        self.assertTrue((root / 'tmp/distroless' / path / 'fixture').is_file())

    def test_tmp_is_writable_with_sticky_bit(self):
        instructions = DOCKERFILE.read_text().replace('\\\n', '').splitlines()
        setup = next(
            line.removeprefix('RUN ') for line in instructions
            if line.startswith('RUN mkdir -p ') and '/tmp/distroless/tmp' in line
        )
        with tempfile.TemporaryDirectory() as directory:
            setup = setup.replace('/tmp/distroless', shlex.quote(directory))
            subprocess.run(['sh', '-e', '-c', 'umask 022; ' + setup], check=True)
            mode = stat.S_IMODE((Path(directory) / 'tmp').stat().st_mode)
            self.assertEqual(mode, 0o1777, f'/tmp mode is {mode:o}')
