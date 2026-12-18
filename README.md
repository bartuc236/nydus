# Nydus Network

Search local OpenCode sessions across projects and profiles. Choose a row to
start its launcher with `--session ID` in the original directory. For a detailed
usage report see [Overseer](https://github.com/bartuc236/overseer).

## Install and run

Linux or WSL, Python 3.11+ with curses and SQLite, an interactive terminal
(40x10 minimum), and OpenCode (database tested with 1.19.6). No pip packages.
Put `~/.local/bin` on PATH.

```sh
git clone https://github.com/bartuc236/nydus.git
cd nydus
mkdir -p ~/.local/bin
ln -s "$PWD/bin/nydus" ~/.local/bin/nydus
nydus --help
nydus --version
nydus
```

| Input | Effect |
| --- | --- |
| Type / Backspace | Filter by title or full path / edit filter |
| Arrows, Page Up/Down, wheel | Move selection |
| Enter or left click | Resume immediately |
| Tab | Cycle profiles when multiple are configured |
| Ctrl+T | Include or hide child sessions marked `[S]` (off at startup) |
| Ctrl+A | Resume using the selected profile's optional API launcher |
| Esc | Exit |

The picker shows the 50 most recently updated matches by default. It searches
the entire snapshot before applying the limit, including when you change profiles
or toggle children. Above the column headings, `50 of 120` means 50 selectable
sessions out of 120 matches for the current profile, search and child filter.
If the terminal
intercepts mouse events or shortcuts, check its key bindings. Missing directories
are never recreated. Only resume sessions in trusted project directories.

## Session limit

`nydus -n 10` or `nydus --limit 200` overrides the limit for one run. Use
`nydus --all` or `nydus -n 0` for all matches. Set the top-level `nydus_limit`
in `profiles.json` to a nonnegative integer for a persistent default (50 if
omitted, 0 for unlimited). `overseer_limit` is independent. A limits-only file
such as `{"nydus_limit": 200}` keeps automatic database discovery.

## Profiles and troubleshooting

With no config, Nydus uses `opencode` on PATH and discovers its database via
OPENCODE_DB, `opencode debug paths db`, older `opencode debug paths`, or
`$XDG_DATA_HOME/opencode/opencode.db` (default data root `~/.local/share`).
Adapt [the example](examples/profiles.example.json) at
`${XDG_CONFIG_HOME:-$HOME/.config}/opencode-tools/profiles.json` for multiple profiles.
Use unique names, absolute or `~/` database paths, and executable names on PATH
or absolute paths, without shell arguments. Launchers must select the matching
database and handle authentication. `api_launcher` must use that same database.
Optional colors: cyan, green, yellow, magenta, blue, red, white.

The picker reads private metadata via read-only SQLite. OpenCode itself can
modify data once launched. Check paths, permissions and the internal `session`
schema after upgrades if a profile fails. Never commit credentials or session data.
Back up profiles and OpenCode data separately; restore them and recreate the link
after a fresh clone. Update with `git pull --ff-only`. Remove the link to uninstall;
keep the config if used by Overseer. From the root run `python3 -m unittest discover
-s tests` for offline terminal tests. [MIT](LICENSE).

---

## The Fleet

| Unit | Mission |
| --- | --- |
| [Overseer](https://github.com/bartuc236/overseer) | Track OpenCode sessions, tokens and costs. |
| **Nydus** | Jump between projects, profiles and sessions. |
| Karax · coming soon | Send tasks and reminders from Telegram to Todoist. |

**Overseer watches. Nydus connects. Karax remembers.**  
*Power overwhelming.*

Still missing part of the fleet? [Warp them all in.](https://github.com/bartuc236#the-fleet)
