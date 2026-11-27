"""Download and restore the research release assets with SHA-256 verification."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from urllib.request import urlopen
import zipfile

ROOT = Path(__file__).resolve().parent
RELEASE = "https://github.com/1GeV/quoridor-research/releases/download/research-2026-11-27/"


def write_verified(stream, target, length, checksum):
    target.parent.mkdir(parents=True, exist_ok=True)
    temp = target.with_name(target.name + ".part")
    digest = hashlib.sha256()
    copied = 0
    try:
        with temp.open("wb") as output:
            while block := stream.read(1024 * 1024):
                copied += len(block)
                if copied > length:
                    raise ValueError(f"Unexpected size for {target.name}")
                digest.update(block)
                output.write(block)
        if copied != length or digest.hexdigest() != checksum:
            raise ValueError(f"Checksum or length mismatch for {target.name}")
        temp.replace(target)
    finally:
        temp.unlink(missing_ok=True)


def target_path(name):
    path = (ROOT / name).resolve()
    if not path.is_relative_to(ROOT / "research"):
        raise ValueError(f"Unexpected restore target {name}")
    return path


def restore(item, cache):
    name = item["asset"]
    archive = cache / name
    if not archive.is_file():
        with urlopen(RELEASE + name, timeout=90) as remote:
            write_verified(remote, archive, item["asset_bytes"], item["asset_sha256"])
    with archive.open("rb") as source:
        if (archive.stat().st_size != item["asset_bytes"] or
                hashlib.file_digest(source, "sha256").hexdigest() != item["asset_sha256"]):
            raise ValueError(f"Corrupt archive {archive}")
    if "members" in item:
        with zipfile.ZipFile(archive) as packed:
            if packed.namelist() != [member["path"] for member in item["members"]]:
                raise ValueError(f"Unexpected entries in {archive}")
            for member in item["members"]:
                with packed.open(member["path"]) as source:
                    write_verified(source, target_path(member["path"]), member["bytes"], member["sha256"])
    else:
        target = target_path(item["restore_path"])
        members = subprocess.check_output(["tar", "-tf", str(archive)], text=True).splitlines()
        if members != [target.name]:
            raise ValueError(f"Unexpected entries in {archive}")
        with subprocess.Popen(["tar", "-xOf", str(archive), target.name], stdout=subprocess.PIPE) as proc:
            write_verified(proc.stdout, target, item["source_bytes"], item["source_sha256"])
            if proc.wait():
                raise RuntimeError(f"tar failed for {archive}")
    print(f"Verified and restored {name}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asset-dir", type=Path, default=ROOT / ".release-downloads")
    parser.add_argument("--only", nargs="+", help="Restore only these release asset filenames")
    parser.add_argument("--list", action="store_true")
    args = parser.parse_args()
    manifest = json.loads((ROOT / "proof-assets.json").read_text(encoding="utf-8"))
    if args.list:
        for item in manifest:
            logical = item.get("source_bytes") or sum(member["bytes"] for member in item["members"])
            print(f'{item["asset"]}: {item["asset_bytes"]:,} download bytes, {logical:,} restored bytes')
        return
    names = {item["asset"] for item in manifest}
    if args.only and not set(args.only) <= names:
        parser.error("unknown release asset; use --list to list the supported names")
    for item in manifest:
        if not args.only or item["asset"] in args.only:
            restore(item, args.asset_dir)


if __name__ == "__main__":
    main()
