import tempfile
import unittest
from pathlib import Path
from fileproof import inventory, compare, duplicates


class FileProofTests(unittest.TestCase):
    def test_changes_and_duplicates(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "a").write_bytes(b"hello")
            (root / "b").write_bytes(b"hello")
            baseline = inventory(root)
            self.assertEqual(duplicates(baseline), [["a", "b"]])
            self.assertEqual(baseline["a"], "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824")
            (root / "a").write_bytes(b"changed")
            (root / "b").unlink()
            (root / "c").touch()
            self.assertEqual(compare(baseline, inventory(root)),
                             {"missing": ["b"], "added": ["c"], "changed": ["a"]})


if __name__ == "__main__":
    unittest.main()
