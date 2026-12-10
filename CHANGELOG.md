# Changelog

## [Unreleased]

- A failed folder update is no longer counted as updated.
- A failed system copy is reported without retrying that file, and it is not described as updated.
- A failed Robocopy no longer reports that the sync succeeded.
- An excluded name that contains spaces is excluded.
- Folders placed next to this checkout are ignored.
- The scripts live in `src/`. A share package still uses `__PAS_System` next to each app folder.

## [1.00]

- First release of the sync scripts.

Published tags are immutable. `v1.00` is the published tag for 1.00.
