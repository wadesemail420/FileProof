# FileProof

A dependency-free Python 3.10+ toolkit for SHA-256 inventories, duplicate detection and directory comparison.

## Usage
Keep manifests outside the scanned directory.

```sh
python fileproof.py scan ./data --manifest baseline.json
python fileproof.py verify ./data --manifest baseline.json
python fileproof.py duplicates ./data
python -m unittest discover -s tests
```

Verification returns 0 for a match, 1 for differences and 2 for input errors. Scan refuses to overwrite existing manifests. No scanned files are deleted or modified.

## Limitations
Early prototype. Skips symbolic links and .git paths. Scan stable, trusted directories only. Hashes establish content equality, not authenticity. Protect baseline manifests and review filenames and hashes before sharing.

MIT licensed.
