#!/usr/bin/env python3
"""Build and verify the Portable App Sync release archive.

Uses only the Python standard library. Intended for local dry-runs and for the
release workflow. Fail closed: incomplete verification exits non-zero and does
not leave an accepted archive or mismatched checksum in place.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]

# Exact installed-product member set. No extras, no omissions, no directory-only
# entries, no symbolic links.
EXPECTED_MEMBERS = (
    "LICENSE",
    "README.md",
    "__PAS_System/PortableAppSync_IncrementVersion.bat",
    "__PAS_System/PortableAppSync_Manager.bat",
    "__PAS_System/PortableAppSync_UpdateAllWorkflow.bat",
    "__PAS_System/_newSyncFolderTemplate/__DownloadToComputer.bat",
    "__PAS_System/_newSyncFolderTemplate/excludedFiles.txt",
    "__PAS_System/v2.version",
    "An example/OnlyThisFileWillBeSynced.txt",
    "An example/ThisFileIsIgnoredInExcludedFiles.txt",
    "An example/__DownloadToComputer.bat",
    "An example/excludedFiles.txt",
)

SOURCE_BY_MEMBER = {
    "LICENSE": REPO_ROOT / "LICENSE",
    "README.md": REPO_ROOT / "packaging" / "README.md",
    "__PAS_System/PortableAppSync_IncrementVersion.bat": (
        REPO_ROOT / "src" / "__PAS_System" / "PortableAppSync_IncrementVersion.bat"
    ),
    "__PAS_System/PortableAppSync_Manager.bat": (
        REPO_ROOT / "src" / "__PAS_System" / "PortableAppSync_Manager.bat"
    ),
    "__PAS_System/PortableAppSync_UpdateAllWorkflow.bat": (
        REPO_ROOT / "src" / "__PAS_System" / "PortableAppSync_UpdateAllWorkflow.bat"
    ),
    "__PAS_System/_newSyncFolderTemplate/__DownloadToComputer.bat": (
        REPO_ROOT
        / "src"
        / "__PAS_System"
        / "_newSyncFolderTemplate"
        / "__DownloadToComputer.bat"
    ),
    "__PAS_System/_newSyncFolderTemplate/excludedFiles.txt": (
        REPO_ROOT / "src" / "__PAS_System" / "_newSyncFolderTemplate" / "excludedFiles.txt"
    ),
    "__PAS_System/v2.version": REPO_ROOT / "src" / "__PAS_System" / "v2.version",
    "An example/OnlyThisFileWillBeSynced.txt": (
        REPO_ROOT / "example" / "OnlyThisFileWillBeSynced.txt"
    ),
    "An example/ThisFileIsIgnoredInExcludedFiles.txt": (
        REPO_ROOT / "example" / "ThisFileIsIgnoredInExcludedFiles.txt"
    ),
    "An example/__DownloadToComputer.bat": REPO_ROOT / "example" / "__DownloadToComputer.bat",
    "An example/excludedFiles.txt": REPO_ROOT / "example" / "excludedFiles.txt",
}

# Installed product counter bytes must stay exactly these values.
SYSTEM_COUNTER_BYTES = b" 2\r\n"

TAG_RE = re.compile(r"^v[0-9]+\.[0-9]+\.[0-9]+$")
UNIX_SYMLINK_MASK = 0o170000
UNIX_SYMLINK_MODE = 0o120000


def die(message: str) -> None:
    print(message, file=sys.stderr)
    raise SystemExit(1)


def unlink_if_exists(path: Path) -> None:
    if path.exists() or path.is_symlink():
        path.unlink()


def refuse_symlink(path: Path, label: str) -> None:
    if path.is_symlink():
        die(f"refusing symbolic link ({label}): {path}")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def is_zip_symlink(info: zipfile.ZipInfo) -> bool:
    # Unix mode lives in the high 16 bits of external_attr.
    mode = (info.external_attr >> 16) & 0xFFFF
    if (mode & UNIX_SYMLINK_MASK) == UNIX_SYMLINK_MODE:
        return True
    # Some producers mark symlinks with create_system=3 and a link flag bit.
    if info.create_system == 3 and (info.external_attr & 0xA0000000) == 0xA0000000:
        return True
    return False


def add_tree(archive: zipfile.ZipFile, source: Path, prefix: str) -> None:
    refuse_symlink(source, "source tree")
    if not source.is_dir():
        die(f"missing source tree: {source}")
    for path in sorted(source.rglob("*")):
        refuse_symlink(path, "source file")
        if path.is_file():
            archive.write(path, str(Path(prefix) / path.relative_to(source)))


def expected_source_bytes() -> dict[str, bytes]:
    payload: dict[str, bytes] = {}
    for member, source in SOURCE_BY_MEMBER.items():
        refuse_symlink(source, "source file")
        if not source.is_file():
            die(f"missing source file for {member}: {source}")
        payload[member] = source.read_bytes()
    return payload


def build_staging(staging: Path) -> None:
    license_path = SOURCE_BY_MEMBER["LICENSE"]
    readme_path = SOURCE_BY_MEMBER["README.md"]
    system_path = REPO_ROOT / "src" / "__PAS_System"
    example_path = REPO_ROOT / "example"

    for path in (license_path, readme_path, system_path, example_path):
        refuse_symlink(path, "required path")
        if not path.exists():
            die(f"missing required path: {path.relative_to(REPO_ROOT)}")

    unlink_if_exists(staging)
    with zipfile.ZipFile(staging, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.write(license_path, "LICENSE")
        archive.write(readme_path, "README.md")
        add_tree(archive, system_path, "__PAS_System")
        add_tree(archive, example_path, "An example")


def verify_archive(path: Path, sources: dict[str, bytes]) -> list[str]:
    try:
        with zipfile.ZipFile(path, "r") as archive:
            bad = archive.testzip()
            if bad is not None:
                die(f"archive CRC failed for member: {bad}")

            infos = archive.infolist()
            names = [info.filename for info in infos]
            name_set = set(names)
            expected_set = set(EXPECTED_MEMBERS)

            if len(names) != len(name_set):
                die("package contains duplicate member names")

            missing = sorted(expected_set - name_set)
            unexpected = sorted(name_set - expected_set)
            if missing:
                die("package missing: " + ", ".join(missing))
            if unexpected:
                die("package unexpected: " + ", ".join(unexpected))
            if len(names) != len(EXPECTED_MEMBERS):
                die(
                    "package member count is "
                    f"{len(names)}, expected {len(EXPECTED_MEMBERS)}"
                )

            for info in infos:
                if info.is_dir():
                    die(f"package contains directory entry: {info.filename}")
                if is_zip_symlink(info):
                    die(f"package contains symbolic link: {info.filename}")
                data = archive.read(info.filename)
                expected = sources[info.filename]
                if data != expected:
                    die(f"package bytes differ from source: {info.filename}")

            counter = archive.read("__PAS_System/v2.version")
            if counter != SYSTEM_COUNTER_BYTES:
                die("system counter is not 2")
            download = archive.read("An example/__DownloadToComputer.bat")
            if b"..\\__PAS_System\\PortableAppSync_Manager.bat" not in download:
                die("example download script lost the relative Manager path")
    except zipfile.BadZipFile as exc:
        die(f"archive is not a valid zip: {exc}")

    return list(EXPECTED_MEMBERS)


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--tag",
        required=True,
        help="Version tag used in the archive filename, e.g. v1.0.2",
    )
    parser.add_argument(
        "--output-dir",
        default=".",
        help="Directory for the zip and .sha256 files (default: cwd)",
    )
    return parser.parse_args(argv)


def main(argv: list[str]) -> int:
    args = parse_args(argv)
    tag = args.tag
    if not TAG_RE.fullmatch(tag):
        die("Tag must look like vMAJOR.MINOR.PATCH.")

    output_dir = Path(args.output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    out = output_dir / f"portable-app-sync-{tag}.zip"
    digest_path = Path(str(out) + ".sha256")
    staging = Path(str(out) + ".partial")
    staging_digest = Path(str(staging) + ".sha256")

    try:
        unlink_if_exists(staging)
        unlink_if_exists(staging_digest)

        sources = expected_source_bytes()
        build_staging(staging)
        names = verify_archive(staging, sources)
        # Digest file must name the final archive basename, not the staging name.
        digest = sha256_file(staging)
        unlink_if_exists(staging_digest)
        staging_digest.write_text(f"{digest}  {out.name}\n", encoding="ascii")
        recorded = staging_digest.read_text(encoding="ascii").split()[0]
        if recorded != digest or sha256_file(staging) != digest:
            die("SHA-256 verification failed")

        # Promote only after the temporary archive and checksum both verify.
        unlink_if_exists(out)
        unlink_if_exists(digest_path)
        staging.replace(out)
        staging_digest.replace(digest_path)

        # Fail closed if promotion somehow diverged.
        if not out.is_file() or not digest_path.is_file():
            unlink_if_exists(out)
            unlink_if_exists(digest_path)
            die("promotion left an incomplete archive or checksum")
        if sha256_file(out) != digest_path.read_text(encoding="ascii").split()[0]:
            unlink_if_exists(out)
            unlink_if_exists(digest_path)
            die("promoted archive and checksum do not match")
        try:
            verify_archive(out, sources)
        except SystemExit:
            unlink_if_exists(out)
            unlink_if_exists(digest_path)
            raise
    except SystemExit:
        unlink_if_exists(staging)
        unlink_if_exists(staging_digest)
        raise
    finally:
        unlink_if_exists(staging)
        unlink_if_exists(staging_digest)

    print(f"archive={out}")
    print(f"sha256_file={digest_path}")
    print(f"sha256={digest_path.read_text(encoding='ascii').split()[0]}")
    print(f"members={len(names)}")
    for name in names:
        print(f"member={name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
