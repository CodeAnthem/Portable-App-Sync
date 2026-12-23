![Portable App Sync copies selected portable-app folders from a share onto a Windows PC](assets/branding/banner-github.webp)

![lines of code](/../images/loc.svg) ![Windows](https://img.shields.io/badge/Windows-0078D6?logo=windows&logoColor=white) [![License: MIT](https://img.shields.io/badge/license-MIT-yellow.svg)](./LICENSE)

Portable App Sync copies one portable-app folder at a time from an SMB share onto this PC.

## Features

- Each share folder can be downloaded on its own.
- An updater at the local root runs the folder updaters already on this PC. A failed folder is not counted as updated.
- The client copy omits `*.url`, `excludedFiles.txt`, `IncrementVersion.bat`, `__DownloadToComputer.bat`, and any name listed in `excludedFiles.txt` that exists on the share.
- The local root is stored in `HKCU\Software\PortableAppSync`.

## Before installing or running

Requires Windows, `robocopy`, and a reachable SMB share.

**Warning:** The sync uses `robocopy /mir`. Files on the PC that are not on the share are deleted.

![A share holds four collections. Each PC receives only the collections selected for it. Mirroring can remove local-only files in those collections.](assets/diagrams/PAS_Illustration.webp)

## Install from a release archive

Download [portable-app-sync-v1.0.1.zip](https://github.com/CodeAnthem/Portable-App-Sync/releases/download/v1.0.1/portable-app-sync-v1.0.1.zip).

The archive contains `__PAS_System` and `An example` side by side, plus `LICENSE` and its own README. Copy those two folders to the share and keep the names. Then run `An example\__DownloadToComputer.bat`.

The archive README describes that layout. It does not use the `src/` paths from this checkout.

## Install from this checkout

Copy `src/__PAS_System` to the share as `__PAS_System`. Copy `example` to the share as `An example`. The download script calls `..\__PAS_System\PortableAppSync_Manager.bat`, so the two folders have to stay siblings.

## Versions and platforms

- Tested: Windows `robocopy` against isolated directories. A normal copy, an excluded name containing spaces, deletion of a local extra, a failed copy, a failed system copy, and a bulk update with one failed folder were run for this tree.
- Supported: Windows with `robocopy` and an SMB share.
- Untested: running the batch file from an SMB share with administrator privileges. The script notes that this does not work.
- Published tags: `v1.00` (historical, not SemVer) and `v1.0.1`. Do not move either tag. See [CHANGELOG.md](CHANGELOG.md).
- The system-update counter is the `v*.version` file inside `__PAS_System`. It is not the release tag. This tree has `v2.version` containing `2`. A PC still on counter `1` recopies the system scripts. A later run with counter `2` on both sides does not.

## Documentation

| Document | Contents |
| --- | --- |
| [AGENTS.md](AGENTS.md) | Rules for an agent editing this repository |
| [CHANGELOG.md](CHANGELOG.md) | Published and unreleased behavior |
| [CONTRIBUTING.md](CONTRIBUTING.md) | How to report a change |
| [packaging/README.md](packaging/README.md) | README placed in a release archive |

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). External pull requests are not accepted for official code. Use the issue forms for bugs and feature requests.

## Support

If you find Portable App Sync useful, consider supporting its development.

<a href="https://www.paypal.com/donate/?hosted_button_id=NX3BCLM4FPFLS"><img src="assets/branding/support.svg" width="248" alt="Support my work"></a>

## License

MIT. See [LICENSE](LICENSE).
