# Agent notes

Portable App Sync copies selected folders from an SMB share onto a Windows PC. It does not sync a folder that was never placed on the share.

Status: `main`. Tag `v1.00` is the historical release and is not SemVer. Later releases use `vMAJOR.MINOR.PATCH`. Published SemVer tag: `v1.0.1`.

## Read order

1. README.md
2. src/__PAS_System/PortableAppSync_Manager.bat
3. CHANGELOG.md

## Layout

- `src/__PAS_System/` is the product. On a share it must sit next to each app folder, under the name `__PAS_System`.
- `example/` is the sample app folder source. Packaging places it in the archive as `An example`. On a share that folder is named `An example` and its download script calls `..\__PAS_System\PortableAppSync_Manager.bat`.
- `assets/branding/` holds this project's banner and the support graphic. `assets/diagrams/` holds the illustration. Do not put those under `src/`.
- `packaging/` holds the release archive builder and the README copied into a release zip.
- `__PAS_System/v*.version` is the system-update counter. It is not the release tag. The current file is `v2.version` and its content is `2`. Do not bump it again unless installed PCs should recopy the system scripts.

A packaged zip keeps `__PAS_System` and `An example` as siblings so those relative paths work. The `v1.00` zip does not include `LICENSE`. Do not replace that file. Packages from `v1.0.1` onward include `LICENSE`.

## Release packaging

Build a candidate archive locally with Python's standard library:

```bash
python3 packaging/build_release_zip.py --tag vX.Y.Z
```

The script writes a temporary archive, verifies the exact 12-member set (rejecting missing files, unexpected files, and symbolic links), compares every member to its source bytes, checks the system-counter bytes, then promotes the zip and `.sha256` only after those checks pass. Failed packaging removes the temporary files and does not leave an invalid final archive or a mismatched checksum. The release workflow runs the same script. Do not dispatch that workflow from an ordinary documentation edit.

The release job sets `permissions.contents: write` for the whole job. GitHub grants job-level permissions to every step in that job; write is required for draft publication (`gh release create`), while earlier steps do not use it. Keep a single job so packaging does not need an artifact upload/download action.

## Workflow pins

| Workflow | Action | Pin | Notes |
| --- | --- | --- | --- |
| `loc.yml`, `release.yml` | `actions/checkout` | `3d3c42e5aac5ba805825da76410c181273ba90b1` (# v7.0.1) | Official GitHub action; full SHA |
| `loc.yml` | `CodeAnthem/GHA-LoC-Badge` | `@v2` | Approved first-party major tag; reviewed `v2.0.2` at `d3cb8b04f50cbe45c6addea8b63b3174e2b26fb2` |

Checkout v7.0.1 is the centrally reviewed preferred pin (reviewed 2026-12-17). The maintainer accepted its documented residual dependency findings: two runtime findings (`undici` high, `semver` moderate) and 35 findings in the full lockfile. This is not a clean vulnerability audit. Recheck centrally when the evidence becomes stale or the pin changes.

Local workflow validation uses actionlint. Record the binary version and SHA-256 of the verified archive in the supervisor evidence for that change.

## Checks

Run the manager from a copy of `src/__PAS_System` on a disposable share, with `HKCU\Software\PortableAppSync` Location pointed at a disposable directory. Restore that registry value afterward.

Cover a file that copies, a name in `excludedFiles.txt` that contains a space, a local file that `/mir` deletes, and a Robocopy failure. A failure must print `Sync Failed` and return an exit code of 8 or higher. A bulk run with one failing folder updater must print `Failed` and return 1.

## Rules

- `robocopy /mir` deletes local files that are not on the share.
- Do not move tag `v1.00` or published SemVer tags such as `v1.0.1`.
- New commits use the approved identity in the CodeAnthem repository standards.
- Do not commit secrets, local account names, or home-directory paths.
- Do not rewrite history.
- Workflows in `.github/workflows/` are not dispatched from an ordinary documentation edit.

## Approval

Ask the maintainer before a push that was not authorized, a tag, a release, a visibility change, a funding or banner change, a license change, a workflow dispatch, or a credential change.

## Current gaps

- The mirror was tested on local directories, not on an SMB share.
