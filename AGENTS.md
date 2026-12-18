# Nydus development

Keep the picker standalone. `bin/nydus` owns the curses UI and direct exec;
`profiles.py` implements the shared configuration contract with Overseer.
Apply the global limit after profile, child and text filters. CLI overrides
`nydus_limit` (default 50, zero unlimited). Count matches before truncating.
Start with children hidden. Keep mouse hit testing aligned with the first data row.
Preserve read-only access, profile/session pairing, terminal restoration before
launch, explicit API selection and argument boundaries. Never run shell strings.
Keep real config, session records and credentials outside the checkout.
Run `python3 -m unittest discover -s tests` on Linux and verify `--help` and
`--version`. Use synthetic databases and stub launchers for terminal tests.
