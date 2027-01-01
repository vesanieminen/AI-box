"""Protect inference/loading while allowing idle dashboards to sleep."""
import importlib.util
import io
import json
from pathlib import Path
import unittest
from unittest.mock import Mock, patch
from urllib.error import URLError

path = Path(__file__).resolve().parents[1] / 'system/local-ai/usr/local/libexec/ollama-idle-suspend.py'
spec = importlib.util.spec_from_file_location('idle_guard', path)
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)


def response(payload):
    return io.BytesIO(json.dumps(payload).encode())


def events(requests):
    frames = [{'type': 'modelStatus', 'data': '{}'},
              {'type': 'inflight', 'data': json.dumps({'operation': 'snapshot', 'requests': requests})}]
    return io.BytesIO(b''.join(b'data: ' + json.dumps(frame).encode() + b'\n\n' for frame in frames))


class DesktopSessionTests(unittest.TestCase):
    def desktop_idle(self, states, stay_awake=False):
        sessions = [f'Class=user\nUser=1000\nType=tty\nRemote=yes\nIdleHint=no\nState={state}\n'
                    for state in states]
        with patch.object(guard, 'STAY_AWAKE') as awake, \
             patch.object(guard, 'command', side_effect=[
                 '\n'.join(str(i) for i in range(len(sessions))), *sessions]):
            awake.exists.return_value = stay_awake
            return guard.desktop_idle()

    def test_ssh_activity_ignores_only_ended_sessions(self):
        for state, expected in (('active', True), ('online', True),
                                ('', True), ('closing', False)):
            with self.subTest(state=state), patch.object(guard, 'command', side_effect=[
                    '1', f'Class=user\nRemote=yes\nState={state}\n']):
                self.assertEqual(guard.ssh_connected(), expected)

    def test_closing_remote_session_does_not_block_suspend(self):
        self.assertTrue(self.desktop_idle(['closing']))

    def test_connected_or_unknown_remote_session_blocks_suspend(self):
        for state in ('active', 'online', ''):
            with self.subTest(state=state):
                self.assertFalse(self.desktop_idle([state]))

    def test_closing_session_does_not_hide_connected_session(self):
        self.assertFalse(self.desktop_idle(['closing', 'active']))

    def test_stay_awake_still_blocks_closing_sessions(self):
        self.assertFalse(self.desktop_idle(['closing'], stay_awake=True))


class ActivityTests(unittest.TestCase):
    def setUp(self):
        ssh = patch.object(guard, 'ssh_connected', return_value=False)
        ssh.start()
        self.addCleanup(ssh.stop)
        service = patch.object(guard, 'command', return_value='active\n')
        service.start()
        self.addCleanup(service.stop)
        maya = patch.object(guard, 'recent_maya_request', return_value=0)
        maya.start()
        self.addCleanup(maya.stop)
        comfy = patch.object(guard, 'recent_comfy_request', return_value=0)
        comfy.start()
        self.addCleanup(comfy.stop)

    def test_stopped_swap_allows_manual_ollama_idle_policy(self):
        with patch.object(guard, 'command', return_value='inactive\n'), \
             patch.object(guard, 'urlopen') as urlopen:
            self.assertFalse(guard.swap_busy())
            urlopen.assert_not_called()

    def test_failed_service_blocks_suspend(self):
        with patch.object(guard, 'command', return_value='failed\n'):
            with self.assertRaises(RuntimeError):
                guard.swap_busy()

    def test_loading_and_stopping_block_suspend(self):
        for state in ('starting', 'stopping'):
            with self.subTest(state=state), patch.object(guard, 'urlopen', return_value=response({'running': [{'state': state}]})):
                self.assertTrue(guard.swap_busy())

    def test_loaded_idle_model_does_not_block_suspend(self):
        with patch.object(guard, 'urlopen', side_effect=[response({'running': [{'state': 'ready'}]}), events([])]):
            self.assertFalse(guard.swap_busy())

    def test_queued_or_streaming_inference_blocks_suspend(self):
        with patch.object(guard, 'urlopen', side_effect=[response({'running': []}), events([{'id': '1'}])]):
            self.assertTrue(guard.swap_busy())

    def test_missing_activity_snapshot_is_an_error(self):
        with patch.object(guard, 'urlopen', side_effect=[response({'running': []}), io.BytesIO(b'')]):
            with self.assertRaises(RuntimeError):
                guard.swap_busy()

    def test_unavailable_swap_is_an_error(self):
        with patch.object(guard, 'urlopen', side_effect=OSError('unavailable')):
            with self.assertRaises(OSError):
                guard.swap_busy()

    def test_ui_port_does_not_count_as_inference_connection(self):
        with patch.object(guard, 'command', return_value='') as command:
            self.assertFalse(guard.ollama_connected())
            selector = command.call_args.args[-1]
            self.assertNotIn(':8000', selector)
            self.assertIn(':5800', selector)
            self.assertIn(':5801', selector)
            self.assertIn(':11434', selector)
            self.assertIn(':5806', selector)
            self.assertIn(':5813', selector)
            self.assertNotIn(':5814', selector)

    def test_standard_model_and_runtime_downloads_block_suspend(self):
        for argv in (b'/usr/bin/docker\0pull\0image\0',
                     b'/usr/bin/docker\0compose\0-f\0compose.yaml\0create\0',
                     b'/usr/bin/python3\0/usr/bin/hf\0download\0model\0',
                     b'/usr/bin/ollama\0pull\0model\0'):
            proc = Mock()
            proc.read_bytes.return_value = argv
            with self.subTest(argv=argv), patch.object(guard, 'Path') as path:
                path.return_value.glob.return_value = [proc]
                self.assertTrue(guard.downloads_active())

    def test_read_only_cli_commands_do_not_count_as_downloads(self):
        for argv in (b'/usr/bin/docker\0stats\0',
                     b'/usr/bin/docker\0compose\0config\0',
                     b'/usr/bin/hf\0--help\0'):
            proc = Mock()
            proc.read_bytes.return_value = argv
            with self.subTest(argv=argv), patch.object(guard, 'Path') as path:
                path.return_value.glob.return_value = [proc]
                self.assertFalse(guard.downloads_active())

    def test_idle_desktop_and_idle_models_allow_suspend(self):
        with patch.object(guard.time, 'time', return_value=2000), \
             patch.object(guard, 'ollama_connected', return_value=False), \
             patch.object(guard, 'swap_busy', return_value=False), \
             patch.object(guard, 'downloads_active', return_value=False), \
             patch.object(guard, 'desktop_idle', return_value=True), \
             patch.object(guard, 'recent_ollama_request', return_value=0), \
             patch.object(guard, 'recent_swap_request', return_value=0):
            _, status = guard.inspect(1000)
            self.assertTrue(status['would_suspend'])

    def test_ssh_reconnect_gap_retains_fifteen_minute_grace(self):
        with patch.object(guard.time, 'time') as clock, \
             patch.object(guard, 'ollama_connected', return_value=False), \
             patch.object(guard, 'swap_busy', return_value=False), \
             patch.object(guard, 'downloads_active', return_value=False), \
             patch.object(guard, 'desktop_idle', return_value=True), \
             patch.object(guard, 'recent_ollama_request', return_value=0), \
             patch.object(guard, 'recent_swap_request', return_value=0), \
             patch.object(guard, 'ssh_connected') as ssh:
            last = 0
            for now, connected, expected in ((2000, True, False),
                                              (2005, False, False),
                                              (2010, True, False),
                                              (2909, False, False),
                                              (2910, False, True)):
                with self.subTest(now=now):
                    clock.return_value = now
                    ssh.return_value = connected
                    last, status = guard.inspect(last)
                    self.assertEqual(status['would_suspend'], expected)
                    if connected:
                        self.assertEqual(last, now)

    def test_completed_inference_resets_idle_deadline(self):
        with patch.object(guard.time, 'time', return_value=2000), \
             patch.object(guard, 'ollama_connected', return_value=False), \
             patch.object(guard, 'swap_busy', return_value=False), \
             patch.object(guard, 'downloads_active', return_value=False), \
             patch.object(guard, 'desktop_idle', return_value=True), \
             patch.object(guard, 'recent_ollama_request', return_value=0), \
             patch.object(guard, 'recent_swap_request', return_value=1990):
            _, status = guard.inspect(1000)
            self.assertFalse(status['would_suspend'])
            self.assertEqual(status['ollama_idle_seconds'], 10)


class MayaActivityTests(unittest.TestCase):
    def setUp(self):
        ssh = patch.object(guard, 'ssh_connected', return_value=False)
        ssh.start()
        self.addCleanup(ssh.stop)

    def test_unloaded_maya_does_not_prevent_suspend(self):
        with patch.object(guard, 'urlopen', side_effect=URLError(ConnectionRefusedError())):
            self.assertEqual(guard.recent_maya_request(), 0)

    def test_idle_dashboard_has_no_inference_activity(self):
        with patch.object(guard, 'urlopen', return_value=response({
                'activity': {'in_flight': 0, 'last_request_at': None}})):
            self.assertEqual(guard.recent_maya_request(), 0)

    def test_queued_or_running_requests_keep_maya_active(self):
        with patch.object(guard.time, 'time', return_value=2000), \
             patch.object(guard, 'urlopen', return_value=response({
                 'activity': {'in_flight': 2, 'last_request_at': 1000}})):
            self.assertEqual(guard.recent_maya_request(), 2000)

    def test_completed_direct_request_preserves_idle_grace(self):
        with patch.object(guard, 'urlopen', return_value=response({
                'activity': {'in_flight': 0, 'last_request_at': 1990}})):
            self.assertEqual(guard.recent_maya_request(), 1990)

    def test_suspend_decision_uses_direct_maya_activity(self):
        for activity, expected in (({'in_flight': 0, 'last_request_at': 1000}, True),
                                   ({'in_flight': 0, 'last_request_at': 1990}, False),
                                   ({'in_flight': 1, 'last_request_at': 1000}, False)):
            with self.subTest(activity=activity), \
                 patch.object(guard.time, 'time', return_value=2000), \
                 patch.object(guard, 'ollama_connected', return_value=False), \
                 patch.object(guard, 'swap_busy', return_value=False), \
                 patch.object(guard, 'downloads_active', return_value=False), \
                 patch.object(guard, 'desktop_idle', return_value=True), \
                 patch.object(guard, 'recent_ollama_request', return_value=0), \
                 patch.object(guard, 'recent_swap_request', return_value=0), \
                 patch.object(guard, 'recent_comfy_request', return_value=0), \
                 patch.object(guard, 'urlopen', return_value=response({'activity': activity})):
                _, status = guard.inspect(1000)
                self.assertEqual(status['would_suspend'], expected)

    def test_unverifiable_activity_prevents_suspend(self):
        for error in (URLError(TimeoutError()), URLError('connection failed')):
            with self.subTest(error=error), patch.object(guard, 'urlopen', side_effect=error):
                with self.assertRaises(URLError):
                    guard.recent_maya_request()
        with patch.object(guard, 'urlopen', return_value=response({})):
            with self.assertRaises(KeyError):
                guard.recent_maya_request()


class ComfyActivityTests(unittest.TestCase):
    def setUp(self):
        ssh = patch.object(guard, 'ssh_connected', return_value=False)
        ssh.start()
        self.addCleanup(ssh.stop)

    def test_stopped_container_does_not_prevent_suspend(self):
        with patch.object(guard, 'urlopen', side_effect=URLError(ConnectionRefusedError())):
            self.assertEqual(guard.recent_comfy_request(), 0)

    def test_open_idle_ui_does_not_count_as_generation(self):
        with patch.object(guard, 'urlopen', side_effect=[
                response({'queue_running': [], 'queue_pending': []}), response({}),
                URLError(ConnectionRefusedError()),
                URLError(ConnectionRefusedError()),
                URLError(ConnectionRefusedError())]):
            self.assertEqual(guard.recent_comfy_request(), 0)

    def test_queued_or_running_image_keeps_machine_active(self):
        for key in ('queue_running', 'queue_pending'):
            queue = {'queue_running': [], 'queue_pending': []}
            queue[key] = [[1, 'prompt-id']]
            with self.subTest(key=key), patch.object(guard.time, 'time', return_value=2000), \
                 patch.object(guard, 'urlopen', side_effect=[
                     response(queue), URLError(ConnectionRefusedError()),
                     URLError(ConnectionRefusedError()), URLError(ConnectionRefusedError())]):
                self.assertEqual(guard.recent_comfy_request(), 2000)

    def test_completed_image_preserves_idle_grace(self):
        with patch.object(guard, 'urlopen', side_effect=[
                response({'queue_running': [], 'queue_pending': []}),
                response({'prompt-id': {'status': {'messages': [
                    ['execution_start', {'timestamp': 1980000}],
                    ['execution_success', {'timestamp': 1990000}]]}}}),
                URLError(ConnectionRefusedError()),
                URLError(ConnectionRefusedError()),
                URLError(ConnectionRefusedError())]):
            self.assertEqual(guard.recent_comfy_request(), 1990)

    def test_newer_comfy_containers_keep_machine_active(self):
        for port in (8189, 8190, 8192):
            def queue(url, **kwargs):
                if url == f'http://127.0.0.1:{port}/queue':
                    return response({'queue_running': [], 'queue_pending': [[1, 'prompt-id']]})
                raise URLError(ConnectionRefusedError())

            with self.subTest(port=port), patch.object(guard.time, 'time', return_value=2000), \
                 patch.object(guard, 'urlopen', side_effect=queue):
                self.assertEqual(guard.recent_comfy_request(), 2000)

    def test_suspend_decision_uses_comfy_activity(self):
        for activity, expected in ((0, True), (1990, False), (2000, False)):
            with self.subTest(activity=activity), \
                 patch.object(guard.time, 'time', return_value=2000), \
                 patch.object(guard, 'ollama_connected', return_value=False), \
                 patch.object(guard, 'swap_busy', return_value=False), \
                 patch.object(guard, 'downloads_active', return_value=False), \
                 patch.object(guard, 'desktop_idle', return_value=True), \
                 patch.object(guard, 'recent_ollama_request', return_value=0), \
                 patch.object(guard, 'recent_swap_request', return_value=0), \
                 patch.object(guard, 'recent_maya_request', return_value=0), \
                 patch.object(guard, 'recent_comfy_request', return_value=activity):
                _, status = guard.inspect(1000)
                self.assertEqual(status['would_suspend'], expected)

    def test_unverifiable_activity_prevents_suspend(self):
        with patch.object(guard, 'urlopen', side_effect=URLError(TimeoutError())):
            with self.assertRaises(URLError):
                guard.recent_comfy_request()
        with patch.object(guard, 'urlopen', return_value=response({})):
            with self.assertRaises(KeyError):
                guard.recent_comfy_request()


if __name__ == '__main__':
    unittest.main()
