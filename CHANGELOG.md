# Changelog

## [Unreleased]

- Repository layout keeps the sample folder source in `example/`; packaging still places it in the archive as `An example`.
- Release packaging is `packaging/build_release_zip.py`, shared by local dry-runs and the release workflow, with exact-member and source-byte verification.
- Obsolete `release.md`, the Draw.io illustration source, and the unused example PNG were removed.

## [1.0.1]

- A failed folder update is no longer counted as updated.
- A failed system copy is reported without retrying that file, and it is not described as updated.
- A failed Robocopy no longer reports that the sync succeeded.
- An excluded name that contains spaces is excluded.
- The system counter is 2. An installation still on 1 recopies the system scripts.

## [1.00]

- First release of the sync scripts.

Published tags are immutable. `v1.00` is the published tag for 1.00.
