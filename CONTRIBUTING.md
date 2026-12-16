# Contributing

Official changes are made by the maintainer, @CodeAnthem.

Open a bug or a feature request with the issue forms. Do not include secrets, credentials, or private identifiers.

External pull requests are not accepted for official code. The license still governs what a reader may do with a copy.

## Checks

Use Windows directories you created for the test. Do not point the sync at a real share or a real PC folder.

Copy `src/__PAS_System` onto that share as `__PAS_System`. Copy `example` beside it as `An example`, or put another sample folder beside it. Set `HKCU\Software\PortableAppSync` Location to the disposable PC folder, run `PortableAppSync_Manager.bat` with the sample folder name and the share path, then restore the registry value.

A successful run prints `Sync Done`. A failed Robocopy prints `Sync Failed` and exits 8 or higher.
