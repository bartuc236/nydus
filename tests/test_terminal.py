import json
import os
import pty
import select
import sqlite3
import subprocess
import tempfile
import termios
import time
import unittest
from pathlib import Path


class Terminal(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / 'test folder'
        self.root.mkdir()
        profiles = []
        for i in range(2):
            path = self.root / f'{i}.db'
            db = sqlite3.connect(path)
            db.execute('CREATE TABLE session(id, directory, title, parent_id, time_updated)')
            db.execute('INSERT INTO session VALUES (?,?,?,?,?)',
                       (f'ses_{i}', str(self.root), f'example{i}', None, 2-i))
            db.execute('INSERT INTO session VALUES (?,?,?,?,?)',
                       ('ses_child', str(self.root), 'child', 'parent', 4))
            db.commit()
            db.close()
            profiles.append(dict(name=f'Team{i}', database=str(path), launcher=self.stub(f'tool{i}')))
        profiles[1]['api_launcher'] = self.stub('api')
        folder = self.root / 'opencode-tools'
        folder.mkdir()
        (folder / 'profiles.json').write_text(json.dumps(dict(profiles=profiles)))

    def stub(self, name):
        tool = self.root / name
        tool.write_text('#!/bin/sh\n' + 'printf "%s %s %s %s" "${0##*/}" "$PWD" "$1" "$2"\n')
        tool.chmod(0o700)
        return str(tool)

    def travel(self, keys, command, suffix, *args):
        master, slave = pty.openpty()
        self.addCleanup(os.close, master)
        self.addCleanup(os.close, slave)
        termios.tcsetwinsize(slave, (24, 100))
        env = dict(os.environ, TERM='xterm-256color', XDG_CONFIG_HOME=str(self.root))
        with subprocess.Popen(['bin/nydus', *args], stdin=slave, stdout=slave, stderr=slave, env=env) as proc:
            output = b''
            try:
                deadline = time.monotonic() + 5
                while time.monotonic() < deadline:
                    if select.select([master], [], [], 0.1)[0]:
                        output += os.read(master, 8192)
                    elif proc.poll() is not None:
                        break
                    if keys and b'Ctrl+A' in output:
                        os.write(master, keys)
                        keys = None
            finally:
                if proc.poll() is None:
                    proc.kill()
        self.assertIn(f'{command} {self.root} --session ses_{suffix}'.encode(), output)
        return output

    def test_limit_after_search_and_profile(self):
        with sqlite3.connect(self.root / '0.db') as db:
            db.executemany('INSERT INTO session VALUES (?,?,?,?,?)',
                           [(f'ses_new{i}', str(self.root), 'recent', None, i+10) for i in range(60)])
        self.assertIn(b'50 of 62', self.travel(b'example1\r', 'tool1', '1'))
        path = self.root / 'opencode-tools/profiles.json'
        path.write_text(json.dumps(dict(json.loads(path.read_text()), nydus_limit=1)))
        self.assertIn(b'1 of 62', self.travel(b'\t\t\r', 'tool1', '1'))
        self.assertIn(b'2 of 62', self.travel(b'\r', 'tool0', 'new59', '-n', '2'))
        self.assertIn(b'62 of 62', self.travel(b'\r', 'tool0', 'new59', '--all'))

    def test_enter(self):
        self.travel(b'\r', 'tool0', '0')

    def test_click(self):
        self.travel(b'\x1b[<0;4;6M\x1b[<0;4;6m', 'tool1', '1')

    def test_search_api(self):
        self.travel(b'EXAMPLE1\x01', 'api', '1')

    def test_tab_children(self):
        self.travel(b'\t\t\x14\r', 'tool1', 'child')
