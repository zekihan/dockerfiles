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
