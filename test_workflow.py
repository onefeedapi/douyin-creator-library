import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from douyin_creator_library import runner, task


class Workflow(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)
        self.config = json.loads((runner.HERE / 'input.json').read_text())
        self.samples = json.loads((runner.HERE / 'responses.json').read_text())
        self.cap = runner.micros(task.plan(self.config)[0][2])

    def test_default_offline_and_resume(self):
        with patch('urllib.request.build_opener', side_effect=AssertionError):
            runner.run(self.path, self.config, self.cap - 1, 10)
            self.assertFalse((self.path / 'state.json').exists())
            first = runner.run(self.path, self.config, self.cap, 1)
            self.assertEqual(first['step'], 1)
            paused = runner.run(self.path, self.config, self.cap, 10)
            self.assertEqual(paused['reserved'], self.cap)
            done = runner.run(self.path, self.config, 1000000, 10)
            self.assertEqual(done['step'], len(self.samples))
            self.assertEqual(done, runner.run(self.path, self.config, 1000000, 10))
            self.assertEqual((self.path / 'results.csv').read_bytes(),
                             (runner.HERE / 'expected.csv').read_bytes())
            with self.assertRaises(ValueError):
                runner.run(self.path, dict(self.config, changed=True), 1000000, 10)

    @patch('douyin_creator_library.runner.time.sleep')
    def test_interrupted_request(self, sleep):
        calls = []

        def fake(key, path, params, token, cap):
            self.assertEqual(cap, self.cap)
            calls.append((params, token))
            if len(calls) == 1:
                raise TimeoutError
            return self.samples[len(calls)-2]

        def resume():
            return runner.run(self.path, self.config, 1000000, 20, 'offline-only', fake)

        with self.assertRaises(TimeoutError):
            resume()
        state = resume()
        self.assertEqual(calls[0], calls[1])
        self.assertEqual(len(set(t for _, t in calls)), len(self.samples))
        self.assertNotIn('offline-only', (self.path / 'state.json').read_text())
        if 'page' in self.samples[0]:
            self.assertEqual(calls[2][0]['cursor'], 'sample-page-two')
            self.assertEqual(state['reserved'], self.cap * 2)
        if 'job' in self.samples[0]['data'].get('item', {}):
            self.assertEqual(calls[2][0], {'job': 'offline-reference', 'view': 'full'})
            self.assertEqual(state['reserved'], 2 * self.cap)
            self.assertTrue((self.path / 'video-001.srt').exists())
            self.assertFalse((self.path / 'video-002.srt').exists())

    def test_bad_receipt(self):
        self.samples[0]['meta']['billing']['amount'] = '12'
        with self.assertRaises(ValueError):
            runner.run(self.path, self.config, 1000000, 1, 'dummy', lambda *a: self.samples[0])
        self.assertIn('pending', json.loads((self.path / 'state.json').read_text()))
        self.assertEqual(runner.safe(' =1'), "' =1")


    @patch('urllib.request.build_opener')
    def test_http_contract_without_network(self, opener):
        from io import BytesIO
        opener.return_value.open.return_value = BytesIO(b'{"code":"ok"}')
        path, params, price = task.plan(self.config)[0]
        runner.request('dummy', path, params, 'same-key', runner.micros(price))
        req = opener.return_value.open.call_args.args[0]
        self.assertTrue(req.full_url.startswith('https://onefeedapi.com/v1/' + path + '?'))
        headers = {k.lower(): v for k, v in req.header_items()}
        self.assertEqual(headers['idempotency-key'], 'same-key')
        self.assertEqual(headers['x-max-price'], price)
        self.assertEqual(headers['authorization'], 'Bearer dummy')

    def test_expired_or_ambiguous_request(self):
        def interrupt(*args):
            raise TimeoutError
        with self.assertRaises(TimeoutError):
            runner.run(self.path, self.config, 1000000, 1, 'dummy', interrupt)
        with patch('douyin_creator_library.runner.time.time', return_value=runner.time.time() + 86400):
            with self.assertRaisesRegex(ValueError, 'retry window'):
                runner.run(self.path, self.config, 1000000, 1, 'dummy', interrupt)


    def test_specific_result(self):
        state = runner.run(self.path, self.config, 1000000, 20)
        rows = list(state['rows'].values())
        self.assertEqual(len(rows),3)
        self.assertNotIn('author',rows[0])

class Increment(unittest.TestCase):
    def test_merge(self):
        with TemporaryDirectory() as root:
            root=Path(root)
            old=root/'old.csv'
            new=runner.HERE/'expected.csv'
            lines=new.read_text(encoding='utf-8-sig').splitlines()
            old.write_text('\n'.join(lines[:-1])+'\n')
            runner.merge(old,new,root/'a')
            self.assertEqual(len((root/'a/new.csv').read_text().splitlines()),2)
            runner.merge(new,new,root/'b')
            self.assertEqual(len((root/'b/new.csv').read_text().splitlines()),1)
            with self.assertRaises(FileExistsError):runner.merge(new,new,root/'b')
            old.write_text(lines[0]+'\nother,'+lines[1].split(',',1)[1])
            with self.assertRaises(ValueError):runner.merge(old,new,root/'c')
