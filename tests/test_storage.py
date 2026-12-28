import tempfile
import unittest
from pathlib import Path

from storage import NameStore


class NameStoreTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.store = NameStore(Path(self.temp_dir.name) / "names.json")

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_add_and_reject_duplicates(self) -> None:
        added, duplicates = self.store.add_names(42, ["Ali", "ali"])

        self.assertEqual((added, duplicates), (1, 1))
        self.assertEqual(self.store.get_names(42), ["Ali"])

    def test_remove_and_clear(self) -> None:
        self.store.add_names(7, ["Hasan", "Husan"])

        self.assertEqual(self.store.remove_name(7, "hasan"), "Hasan")
        self.assertEqual(self.store.get_names(7), ["Husan"])

        self.store.clear(7)
        self.assertEqual(self.store.get_names(7), [])


if __name__ == "__main__":
    unittest.main()
