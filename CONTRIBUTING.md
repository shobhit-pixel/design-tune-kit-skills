# Contributing

1. Open an issue describing the change.
2. Write original material. Do not paste third-party documentation, templates or assets.
3. Keep skill names stable. After editing knowledge entries or a skill's related IDs, run `python scripts/sync_skill_references.py`.
4. Run `python -m unittest discover -s tests -v`; for demo or site changes also run `scripts/demo_qa.py` and `scripts/site_qa.py`.

This repository is generated from a maintainer source tree, so accepted changes are applied there and republished.

Release notes live in `docs/releases/`. Every release adds one and a changelog entry.
