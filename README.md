# Portable App Sync

Portable App Sync copies portable-app folders from an SMB share onto this PC, one folder at a time.

## Features

- Each share folder can be downloaded on its own.
- An updater at the local root runs the updaters already on this PC.
- The client copy omits `*.url`, `excludedFiles.txt`, `IncrementVersion.bat`, `__DownloadToComputer.bat`, and any name listed in `excludedFiles.txt` that exists on the share.
- The local root is stored in `HKCU\Software\PortableAppSync`.

## Quick start

Requires Windows, `robocopy`, and a reachable SMB share.

The sync uses `robocopy /mir`. Files on the PC that are not on the share are deleted.

The share layout is two sibling folders, `__PAS_System` and `An example`. In this repository those folders are `src/__PAS_System` and `examples/An example`. Copy both onto the share under those sibling names, then run `An example\__DownloadToComputer.bat`.

![Illustration of a share folder and the PC copy](assets/images/PAS_Illustration.png)

## Versions and platforms

- Tested: Windows `robocopy` against isolated directories. A normal copy, an excluded name containing spaces, deletion of a local extra, and a failed copy were run for this tree.
- Supported: Windows with `robocopy` and an SMB share.
- Untested: running the batch file from an SMB share with administrator privileges. The script notes that this does not work.
- Released version: `v1.00`. That tag stays where it is. See [CHANGELOG.md](CHANGELOG.md).

## Documentation

| Document | Contents |
| --- | --- |
| [AGENTS.md](AGENTS.md) | Rules for an agent editing this repository |
| [CHANGELOG.md](CHANGELOG.md) | Published and unreleased behavior |
| [CONTRIBUTING.md](CONTRIBUTING.md) | How to report a change |

## Support

If you find Portable App Sync useful, consider supporting its development.

<a href="https://www.paypal.com/donate/?hosted_button_id=NX3BCLM4FPFLS"><img src="assets/branding/support.svg" width="248" alt="Support my work"></a>

## License

MIT. See [LICENSE](LICENSE).
