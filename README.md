# playgta5-mods

Local modifications to a third-party GTA V browser launcher (upstream: see git remote -v of the original clone). Contains no game assets.

## Upstream

Modified clone (~/playgta5-2):
```
origin	https://github.com/alihammoud21/playgta5 (fetch)
origin	https://github.com/alihammoud21/playgta5 (push)
```

Original clone (~/playgta5-1):
```
origin	https://github.com/shadany7824/playgta5 (fetch)
origin	https://github.com/shadany7824/playgta5 (push)
```

## Contents

- patch_gta.py, serve_local.py: launcher scripts (serve_local.py is the locally modified version).
- tests/: test files for supervisor, graphics presets and gamepad.
- modifications.patch: git diff of the tracked modifications to serve_local.py.
