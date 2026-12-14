"""Local file integrity monitor that computes SHA-256 hashes for a test folder."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

DEFAULT_CHUNK_SIZE = 65536
DEFAULT_FOLDER = Path(__file__).resolve().parent / "test_folder"
BASELINE_FILE = Path(__file__).resolve().parent / ".hash_baseline.json"


def hash_file(path: str | Path, chunk_size: int = DEFAULT_CHUNK_SIZE) -> str | None:
    """Read a file in chunks and return its SHA-256 hex digest, or None on error."""
    if chunk_size <= 0:
        raise ValueError("chunk_size must be a positive integer")

    file_path = Path(path)
    sha256 = hashlib.sha256()

    try:
        with file_path.open("rb") as f:
            while chunk := f.read(chunk_size):
                sha256.update(chunk)
    except FileNotFoundError:
        print(f"[ERROR] Missing file: {file_path}", file=sys.stderr)
        return None
    except PermissionError:
        print(f"[ERROR] Unreadable file (permission denied): {file_path}", file=sys.stderr)
        return None
    except IsADirectoryError:
        print(f"[ERROR] Expected a file, found a directory: {file_path}", file=sys.stderr)
        return None
    except OSError as exc:
        print(f"[ERROR] Could not read {file_path}: {exc}", file=sys.stderr)
        return None

    return sha256.hexdigest()


def hash_folder(folder: str | Path = DEFAULT_FOLDER) -> dict[str, str | None]:
    """Compute and print SHA-256 hashes for every file in the given folder."""
    folder_path = Path(folder)
    if not folder_path.exists():
        print(f"[ERROR] Missing folder: {folder_path}", file=sys.stderr)
        return {}
    if not folder_path.is_dir():
        print(f"[ERROR] Not a directory: {folder_path}", file=sys.stderr)
        return {}

    results: dict[str, str | None] = {}
    entries = sorted(p for p in folder_path.iterdir() if p.is_file())

    for entry in entries:
        digest = hash_file(entry)
        results[entry.name] = digest
        if digest is not None:
            print(f"{entry.name}: {digest}")
        else:
            print(f"{entry.name}: <unreadable>")

    return results


def compare_with_baseline(
    current: dict[str, str | None], baseline_path: Path = BASELINE_FILE
) -> None:
    """Compare current hashes against a saved baseline and save the latest snapshot."""
    if baseline_path.exists():
        previous = json.loads(baseline_path.read_text(encoding="utf-8"))
        print("\nComparison against previous run:")
        all_names = sorted(set(previous) | set(current))
        changes_found = False
        for name in all_names:
            old_hash = previous.get(name)
            new_hash = current.get(name)
            if old_hash is None:
                print(f"  [ADDED]    {name}: {new_hash}")
                changes_found = True
            elif new_hash is None:
                print(f"  [REMOVED]  {name} (was {old_hash})")
                changes_found = True
            elif old_hash != new_hash:
                print(f"  [MODIFIED] {name}")
                print(f"             old: {old_hash}")
                print(f"             new: {new_hash}")
                changes_found = True
        if not changes_found:
            print("  No changes detected (all hashes identical).")
    else:
        print("\nNo baseline found; saving current hashes as baseline.")

    baseline_path.write_text(json.dumps(current, indent=2), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Compute SHA-256 hashes for files in your local test_folder."
    )
    parser.add_argument(
        "--folder",
        type=Path,
        default=DEFAULT_FOLDER,
        help="Path to the local folder to hash (default: ./test_folder)",
    )
    parser.add_argument(
        "--compare",
        action="store_true",
        help="Compare hashes against the previous baseline run and update it",
    )
    args = parser.parse_args()

    results = hash_folder(args.folder)
    if args.compare and results:
        compare_with_baseline(results)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
