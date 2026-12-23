# Portable App Sync

This archive is the product. `__PAS_System` and `An example` are already siblings.

## Install

Requires Windows, `robocopy`, and a reachable SMB share.

**Warning:** The sync uses `robocopy /mir`. Files on the PC that are not on the share are deleted.

Copy both folders to the share and keep those names. Then run `An example\__DownloadToComputer.bat`.

The local root is stored in `HKCU\Software\PortableAppSync`.

## License

MIT. In this archive the license text is the sibling file `LICENSE`.
