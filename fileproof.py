"""Standalone SHA-256 file inventory and comparison."""
import argparse
import hashlib
import json
from pathlib import Path


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def inventory(root):
    root = Path(root)
    if not root.is_dir():
        raise ValueError("Expected a directory")
    result = {}
    for path in sorted(root.rglob("*")):
        if path.is_symlink() or ".git" in path.relative_to(root).parts:
            continue
        if path.is_file():
            result[path.relative_to(root).as_posix()] = digest(path)
    return result


def compare(expected, actual):
    return {
        "missing": sorted(expected.keys() - actual.keys()),
        "added": sorted(actual.keys() - expected.keys()),
        "changed": sorted(k for k in expected.keys() & actual.keys()
                          if expected[k] != actual[k]),
    }


def duplicates(entries):
    groups = {}
    for name, checksum in entries.items():
        groups.setdefault(checksum, []).append(name)
    return [sorted(names) for _, names in sorted(groups.items()) if len(names) > 1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["scan", "verify", "duplicates"])
    parser.add_argument("directory", type=Path)
    parser.add_argument("--manifest", type=Path)
    args = parser.parse_args()
    try:
        if args.manifest and args.manifest.resolve().is_relative_to(args.directory.resolve()):
            parser.error("Keep the manifest outside the scanned directory")
        entries = inventory(args.directory)
        if args.command == "scan":
            output = json.dumps(entries, indent=2, sort_keys=True) + "\n"
            if args.manifest:
                with args.manifest.open("x", encoding="utf-8") as stream:
                    stream.write(output)
            else:
                print(output, end="")
        elif args.command == "duplicates":
            print(json.dumps(duplicates(entries), indent=2))
        else:
            if not args.manifest:
                parser.error("verify requires --manifest")
            expected = json.loads(args.manifest.read_text(encoding="utf-8"))
            if not isinstance(expected, dict) or not all(
                isinstance(k, str) and isinstance(v, str) and len(v) == 64
                and all(c in "0123456789abcdef" for c in v)
                for k, v in expected.items()
            ):
                raise ValueError("Invalid manifest")
            changes = compare(expected, entries)
            print(json.dumps(changes, indent=2))
            return int(any(changes.values()))
    except (OSError, ValueError) as exc:
        parser.exit(2, f"Error: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
