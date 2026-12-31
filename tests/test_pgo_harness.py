"""Offline safety and regression tests; never contacts Kubernetes or Docker."""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

PATH = Path(__file__).resolve().parents[1] / 'crunchy-postgres-vectorchord/pgo-test/run.py'
spec = importlib.util.spec_from_file_location('pgo', PATH)
pgo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pgo)
IMAGE = 'example/candidate@sha256:' + 'a' * 64


class HarnessTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        operator = self.root / 'operator.yaml'
        operator.write_text('kind: List\nitems: []\n')
        self.argv = ['--allow-disposable-cluster', '--image', IMAGE,
                     '--backrest-image', IMAGE, '--node-image', IMAGE,
                     '--operator-manifest', str(operator), '--output', str(self.root / 'out.json')]
        self.args = pgo.arguments(self.argv)
        self.h = pgo.Harness(self.args, self.root)

    def test_waits_share_one_phase_timeout_and_limit_the_last_sleep(self):
        self.args.timeout = 4
        now = 0

        def advance(seconds):
            nonlocal now
            now += seconds

        with patch.object(pgo.time, 'monotonic', lambda: now), patch.object(pgo.time, 'sleep', advance):
            harness = pgo.Harness(self.args, self.root)
            self.assertTrue(harness.wait(lambda: now >= 3))
            with self.assertRaisesRegex(RuntimeError, 'timed out'):
                harness.wait(lambda: False)
            self.assertEqual(now, 4)

    def test_wait_rejects_a_result_after_the_deadline(self):
        self.args.timeout = 1
        now = 0

        def slow_check():
            nonlocal now
            now += 2
            return True

        with patch.object(pgo.time, 'monotonic', lambda: now), self.assertRaisesRegex(RuntimeError, 'timed out'):
            pgo.Harness(self.args, self.root).wait(slow_check)

    def test_commands_use_remaining_phase_time_but_cleanup_has_its_own_budget(self):
        self.args.timeout = 5
        now = 0
        commands = []

        def run(argv, data=None, timeout=180):
            nonlocal now
            commands.append((argv[1], timeout))
            now += 2
            if argv[0] == 'kubectl':
                raise RuntimeError('stop at operator manifest')
            return ''

        with patch.object(pgo.time, 'monotonic', lambda: now), patch.object(pgo, 'run', run):
            harness = pgo.Harness(self.args, self.root)
            with self.assertRaisesRegex(RuntimeError, 'operator manifest'):
                harness.execute()
            now += 10
            harness.finish()
        self.assertEqual(commands, [('get', 5), ('create', 3), ('--kubeconfig', 5), ('delete', 180)])
        self.assertEqual(harness.evidence['cleanup'], 'passed')

    def test_opt_in_and_immutable_images_required(self):
        for args in (self.argv[1:], [a.replace(IMAGE, 'latest') for a in self.argv]):
            with self.assertRaises(SystemExit):
                pgo.arguments(args)

    def test_private_context_on_every_kubectl_command(self):
        with patch.object(pgo, 'run', return_value='') as run:
            self.h.k('get', 'pods')
        command = run.call_args.args[0]
        self.assertEqual(command[1:5], ['--kubeconfig', self.h.config, '--context', 'kind-' + self.h.name])
        self.assertEqual(command[command.index('-n') + 1], 'pgo-test')

    def test_operator_install_preserves_manifest_namespace(self):
        self.args.operator_manifest.write_text(json.dumps({
            'kind': 'List', 'items': [
                {'kind': 'Namespace', 'metadata': {'name': 'operator'}},
                {'kind': 'ServiceAccount', 'metadata': {'name': 'pgo', 'namespace': 'operator'}},
            ]}))

        def run(argv, *args, **kwargs):
            if argv[0] == 'kubectl' and 'apply' in argv:
                self.assertEqual(argv[1:5], ['--kubeconfig', self.h.config, '--context', 'kind-' + self.h.name])
                self.assertIn(str(self.args.operator_manifest), argv)
                self.assertNotIn('-n', argv)
                self.assertNotIn('--namespace', argv)
                raise RuntimeError('stop after operator installation')
            return ''

        with patch.object(pgo, 'run', side_effect=run), \
                self.assertRaisesRegex(RuntimeError, 'stop after operator installation'):
            self.h.execute()

    def test_restore_pins_backup_and_exact_image(self):
        spec = pgo.manifest('recovered', IMAGE, IMAGE, '20261027-010101F')['spec']
        self.assertEqual(spec['image'], IMAGE)
        self.assertEqual(spec['instances'][0]['replicas'], 2)
        self.assertEqual(spec['dataSource']['postgresCluster']['options'],
                         ['--type=immediate', '--set=20261027-010101F'])
        self.assertNotIn('s3', json.dumps(spec))

    def test_diagnostics_do_not_leak_secrets_or_messages(self):
        pods = [{'metadata': {'name': 'test', 'annotations': {'password': 'SECRET'}},
                 'spec': {'env': 'SECRET'}, 'status': {'phase': 'Pending', 'message': 'SECRET',
                 'containerStatuses': [{'name': 'database', 'ready': False,
                                        'state': {'waiting': {'message': 'SECRET'}}}]}}]
        self.assertNotIn('SECRET', json.dumps(pgo.sanitized_pods(pods)))

    def test_cleanup_only_owned_kind_cluster_and_failure_recorded(self):
        self.h.created = True
        self.h.evidence['result'] = 'failed'
        with patch.object(pgo, 'run', side_effect=RuntimeError('secret error')) as run:
            self.h.finish()
        self.assertEqual(run.call_args.args[0], ['kind', 'delete', 'cluster', '--name', self.h.name,
                                               '--kubeconfig', self.h.config])
        evidence = json.loads(self.args.output.read_text())
        self.assertEqual(evidence['cleanup'], 'failed')
        self.assertEqual(evidence['remainingKindCluster'], self.h.name)
        self.assertNotIn('secret', self.args.output.read_text())

    def test_existing_cluster_is_never_deleted(self):
        with patch.object(pgo, 'run', return_value=self.h.name):
            with self.assertRaises(RuntimeError):
                self.h.execute()
        self.assertFalse(self.h.created)

    def test_large_operator_crd_does_not_require_last_applied_annotation(self):
        self.args.operator_manifest.write_text(json.dumps({
            'kind': 'CustomResourceDefinition', 'metadata': {'name': 'fixture'},
            'spec': {'description': 'x' * 262144}}))
        installed = []

        def kubectl(*args, **kwargs):
            if args[0] == 'apply':
                size = len(self.args.operator_manifest.read_bytes())
                if '--server-side' not in args and size > 262144:
                    raise RuntimeError('last-applied annotation exceeds Kubernetes limit')
                installed.append(self.args.operator_manifest)
                return ''
            raise RuntimeError('stop after operator installation')

        with patch.object(pgo, 'run', return_value=''), \
                patch.object(self.h, 'k', side_effect=kubectl):
            with self.assertRaisesRegex(RuntimeError, 'stop after operator installation'):
                self.h.execute()
        self.assertEqual(installed, [self.args.operator_manifest])

    def test_cleanup_uses_private_config_even_when_ambient_config_is_invalid(self):
        # Model kind's config selection at the subprocess boundary. Invalid
        # ambient config must not turn an otherwise successful cleanup into a
        # failure, whether selected through KUBECONFIG or the default HOME path.
        ambient = self.root / '.kube/config'
        ambient.parent.mkdir()
        ambient.write_text('invalid kubeconfig fixture')
        private = Path(self.h.config)
        private.write_text('{}')
        self.h.created = True
        selected = []

        def kind_delete(argv, **kwargs):
            self.assertEqual(argv[:3], ['kind', 'delete', 'cluster'])
            self.assertEqual(argv[argv.index('--name') + 1], self.h.name)
            config = (argv[argv.index('--kubeconfig') + 1] if '--kubeconfig' in argv
                      else os.environ.get('KUBECONFIG', str(ambient)))
            selected.append(config)
            try:
                json.loads(Path(config).read_text())
            except ValueError:
                return subprocess.CompletedProcess(argv, 1, '', 'invalid kubeconfig')
            return subprocess.CompletedProcess(argv, 0, '', '')

        for use_env in (False, True):
            with self.subTest(kubeconfig_env=use_env):
                env = {**os.environ, 'HOME': str(self.root)}
                env.pop('KUBECONFIG', None)
                if use_env:
                    env['KUBECONFIG'] = str(ambient)
                with patch.dict(os.environ, env, clear=True), \
                        patch.object(self.h, 'k', return_value='{"items": []}'), \
                        patch.object(pgo.subprocess, 'run', side_effect=kind_delete):
                    self.h.finish()
                self.assertEqual(self.h.evidence['cleanup'], 'passed')
                self.assertEqual(selected[-1], self.h.config)
                self.assertEqual(ambient.read_text(), 'invalid kubeconfig fixture')

    def test_recovery_sequence_and_non_destructive_verifier(self):
        calls = []
        initial_conditions = iter([[], [{'type': 'PGBackRestReplicaCreate', 'status': 'False'}],
                                   [{'type': 'PGBackRestReplicaCreate', 'status': 'True'}]])
        timeline_ready = iter(['f', 't'])
        self.h.members = lambda cluster: ('source-old', 'source-new') if self.h.stage != 'replica promotion' else ('source-new', 'source-old')
        self.h.apply = lambda obj: calls.append(('apply', obj))
        self.h.check = lambda pod: calls.append(('check', pod))
        def sql(pod, text):
            calls.append(('sql', text))
            if 'pg_control_checkpoint()' in text:
                return next(timeline_ready)
            return '1000' if 'count(*)' in text else ('t' if self.h.stage == 'source reconciliation' else 'f')
        self.h.sql = sql
        def kubectl(*args, **kwargs):
            calls.append(('k', args))
            if args[:3] == ('get', 'postgrescluster', 'source'):
                return json.dumps({'status': {'conditions': next(initial_conditions)}})
            if 'info' in args:
                return json.dumps([{'backup': [{'type': 'full', 'timestamp': {'stop': 1},
                                               'label': '20261027-010101F'}]}])
            return ''
        self.h.k = kubectl
        with patch.object(pgo, 'run', return_value=''), patch.object(pgo.time, 'sleep'):
            self.h.execute()
        self.assertEqual(len(self.h.evidence['stages']), 4)
        initial_backups = [i for i, c in enumerate(calls)
                           if c[0] == 'k' and c[1][:3] == ('get', 'postgrescluster', 'source')]
        self.assertEqual(len(initial_backups), 3)
        seed = next(i for i, c in enumerate(calls) if c[0] == 'sql')
        switchover = next(i for i, c in enumerate(calls) if c[0] == 'k' and 'switchover' in c[1])
        self.assertLess(initial_backups[-1], seed)
        self.assertLess(seed, switchover)
        backup = next(i for i, c in enumerate(calls) if c[0] == 'k' and 'backup' in c[1])
        checkpoint = calls.index(('sql', 'CHECKPOINT;'))
        timelines = [i for i, c in enumerate(calls)
                     if c[0] == 'sql' and 'pg_control_checkpoint()' in c[1]]
        self.assertEqual(len(timelines), 2)
        self.assertLess(switchover, checkpoint)
        self.assertLess(checkpoint, timelines[0])
        self.assertLess(timelines[-1], backup)
        drop = calls.index(('sql', 'DROP TABLE embeddings;'))
        restore = next(i for i, c in enumerate(calls) if c[0] == 'apply' and c[1]['metadata']['name'] == 'recovered')
        self.assertLess(backup, drop)
        self.assertLess(drop, restore)
        verify = (PATH.parent / 'verify.sql').read_text()
        self.assertNotIn('CREATE', verify)
        self.assertNotIn('DROP', verify)
        self.assertIn('embeddings_idx', verify)
        self.assertIn('IS DISTINCT FROM 500', verify)


if __name__ == '__main__':
    unittest.main()
