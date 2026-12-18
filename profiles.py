"""Local OpenCode profile discovery. No credentials or shell commands."""
import json
import os
import sqlite3
import subprocess
from contextlib import closing, contextmanager
from pathlib import Path


def xdg(key, default):
    path = Path(os.getenv(key, ''))
    return path if path.is_absolute() else Path.home() / default


def default_db():
    if os.getenv('OPENCODE_DB'):
        return xdg('XDG_DATA_HOME', '.local/share') / 'opencode' / os.environ['OPENCODE_DB']
    for args in [('db',), ()]:
        try:
            result = subprocess.run(['opencode', 'debug', 'paths', *args], timeout=6,
                                    capture_output=True, text=True)
        except (OSError, subprocess.TimeoutExpired):
            break
        if result.returncode:
            continue
        for line in result.stdout.splitlines():
            if args and line.startswith('/'):
                return Path(line)
            parts = line.split(maxsplit=1)
            if len(parts) == 2 and parts[0] == 'data' and parts[1].startswith('/'):
                return Path(parts[1]) / 'opencode.db'
    return xdg('XDG_DATA_HOME', '.local/share') / 'opencode/opencode.db'


def settings(key, override):
    path = xdg('XDG_CONFIG_HOME', '.config') / 'opencode-tools/profiles.json'
    try:
        doc = json.loads(path.read_text(encoding='utf8'))
    except FileNotFoundError:
        doc = {}
    if not isinstance(doc, dict):
        raise ValueError(f'{path}: expected a JSON object')
    limit = doc.get(key, 50) if override is None else override
    if type(limit) is not int or not 0 <= limit < 2**63:
        raise ValueError(f'{key}: expected a nonnegative 64-bit integer')
    if 'profiles' not in doc:
        return [dict(name='Default', database=default_db(), launcher='opencode')], limit
    rows = doc['profiles']
    if not isinstance(rows, list) or not rows:
        raise ValueError(f'{path}: expected a nonempty profiles array')
    names = set()
    for row in rows:
        if not isinstance(row, dict) or not all(
            isinstance(row.get(k), str) and row[k].strip() and row[k].isprintable()
            for k in {'name', 'database', 'launcher', *row}
        ):
            raise ValueError(f'{path}: expected name, database and launcher strings')
        name = row['name'].casefold()
        if name in names:
            raise ValueError(f'{path}: duplicate profile {name}')
        names.add(name)
        row['database'] = Path(row['database']).expanduser()
        if not row['database'].is_absolute():
            raise ValueError(f'{name}: use an absolute database path or ~/')
    return rows, limit


@contextmanager
def database(profile):
    try:
        uri = profile['database'].as_uri() + '?mode=ro'
        with closing(sqlite3.connect(uri, uri=True)) as db:
            db.execute('PRAGMA query_only=ON')
            yield db
    except sqlite3.Error as exc:
        raise ValueError(f"{profile['name']}: check database path and OpenCode schema: {exc}") from exc
