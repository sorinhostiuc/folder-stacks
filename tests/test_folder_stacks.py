import importlib.util
import unittest
from pathlib import Path


SOURCE = Path(__file__).resolve().parents[1] / "folder_stacks.py"
SPEC = importlib.util.spec_from_file_location("folder_stacks", SOURCE)
folder_stacks = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(folder_stacks)


class FolderStacksTests(unittest.TestCase):
    def test_human_readable_sizes(self):
        self.assertEqual(folder_stacks.hsz(512), "512 B")
        self.assertEqual(folder_stacks.hsz(1536), "1.5 KB")

    def test_unknown_language_falls_back_to_romanian(self):
        folder_stacks.set_lang("unknown")
        self.assertEqual(folder_stacks.L("add_folder"), "Adauga folder")

    def test_english_translation(self):
        folder_stacks.set_lang("en")
        self.assertEqual(folder_stacks.L("add_folder"), "Add folder")


if __name__ == "__main__":
    unittest.main()
