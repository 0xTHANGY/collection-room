# Collection Room checks

Run `python3 tools/check_all.py` for the fast checks or add `--slow` to check the Records shelf and item modals in Chromium. The suite needs Python 3.10+, Pillow and, for the browser checks, Playwright with Chromium. The existing shoe-support verifier also needs its existing NumPy and OpenCV dependencies. Checks start and stop their own loopback server when needed. Use `--port PORT` to choose its port, `--list` for check names, and `--only NAME` to run a single check.

Diff checks default to the merge base of HEAD and `cc239d2`. Pass `--base REF` to compare a standalone change against its actual starting commit. Tracked, unstaged and untracked changes are included. When a detail asset changes, the whitelist permits detail files, edits to item `detail_images`, and edits to cache tokens only.

Use `python3 tools/check_all.py --update-baseline` **only with owner approval**. It replaces the ID and story snapshots using the working catalog and original hub data. The initial snapshots came directly from `cc239d2`. Review and commit the snapshot diff alongside the approved change.
