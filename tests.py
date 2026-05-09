"""
Test suite for dedu.py

Run with: python -m pytest tests.py -v
Or: python tests.py
"""

import os
import tempfile
import unittest
from dedu import FileDuplicateFinder, LineDuplicateRemover


class TestFileDuplicateFinder(unittest.TestCase):
    """Test file deduplication functionality"""

    def setUp(self):
        """Create temporary test files"""
        self.temp_dir = tempfile.TemporaryDirectory()
        self.finder = FileDuplicateFinder()

    def tearDown(self):
        """Cleanup temporary files"""
        self.temp_dir.cleanup()

    def test_find_duplicate_files(self):
        """Test finding duplicate files"""
        # Create test files with same content
        file1 = os.path.join(self.temp_dir.name, "file1.txt")
        file2 = os.path.join(self.temp_dir.name, "file2.txt")
        file3 = os.path.join(self.temp_dir.name, "file3.txt")

        with open(file1, "w") as f:
            f.write("identical content")
        with open(file2, "w") as f:
            f.write("identical content")
        with open(file3, "w") as f:
            f.write("different content")

        self.finder.scan_file(file1)
        self.finder.scan_file(file2)
        self.finder.scan_file(file3)

        duplicates = self.finder.find_duplicates()
        self.assertEqual(len(duplicates), 1, "Should find one duplicate group")
        self.assertEqual(
            len(list(duplicates.values())[0]), 2, "Group should have 2 files"
        )

    def test_no_duplicates(self):
        """Test when there are no duplicates"""
        file1 = os.path.join(self.temp_dir.name, "file1.txt")
        file2 = os.path.join(self.temp_dir.name, "file2.txt")

        with open(file1, "w") as f:
            f.write("content 1")
        with open(file2, "w") as f:
            f.write("content 2")

        self.finder.scan_file(file1)
        self.finder.scan_file(file2)

        duplicates = self.finder.find_duplicates()
        self.assertEqual(len(duplicates), 0, "Should find no duplicates")

    def test_get_file_hash(self):
        """Test file hashing"""
        test_file = os.path.join(self.temp_dir.name, "test.txt")
        with open(test_file, "w") as f:
            f.write("test content")

        hash1 = self.finder.get_file_hash(test_file)
        hash2 = self.finder.get_file_hash(test_file)

        self.assertEqual(hash1, hash2, "Same file should have same hash")
        self.assertEqual(len(hash1), 64, "SHA256 hash should be 64 characters")


class TestLineDuplicateRemover(unittest.TestCase):
    """Test line deduplication functionality"""

    def setUp(self):
        """Setup test data"""
        self.remover = LineDuplicateRemover()
        self.temp_dir = tempfile.TemporaryDirectory()

    def tearDown(self):
        """Cleanup"""
        self.temp_dir.cleanup()

    def test_remove_duplicate_lines(self):
        """Test basic line deduplication"""
        test_file = os.path.join(self.temp_dir.name, "test.txt")
        with open(test_file, "w") as f:
            f.write("apple\nbanana\napple\ncherry\nbanana\n")

        result = self.remover.deduplicate_file(test_file)
        self.assertEqual(len(result), 3, "Should have 3 unique lines")

    def test_preserve_order(self):
        """Test that order is preserved"""
        test_file = os.path.join(self.temp_dir.name, "test.txt")
        with open(test_file, "w") as f:
            f.write("apple\nbanana\napple\ncherry\n")

        result = self.remover.deduplicate_file(test_file)
        lines = [line.strip() for line in result]

        self.assertEqual(lines[0], "apple")
        self.assertEqual(lines[1], "banana")
        self.assertEqual(lines[2], "cherry")

    def test_case_sensitive(self):
        """Test case-sensitive deduplication"""
        remover = LineDuplicateRemover(case_sensitive=True)
        test_file = os.path.join(self.temp_dir.name, "test.txt")
        with open(test_file, "w") as f:
            f.write("Apple\napple\nAPPLE\n")

        result = remover.deduplicate_file(test_file)
        self.assertEqual(len(result), 3, "Should have 3 unique lines (case-sensitive)")

    def test_case_insensitive(self):
        """Test case-insensitive deduplication"""
        remover = LineDuplicateRemover(case_sensitive=False)
        test_file = os.path.join(self.temp_dir.name, "test.txt")
        with open(test_file, "w") as f:
            f.write("Apple\napple\nAPPLE\n")

        result = remover.deduplicate_file(test_file)
        self.assertEqual(len(result), 1, "Should have 1 unique line (case-insensitive)")

    def test_deduplicate_text(self):
        """Test text deduplication"""
        text = "apple\nbanana\napple\ncherry\n"
        result = self.remover.deduplicate_text(text)

        lines = result.split("\n")
        non_empty = [l for l in lines if l]
        self.assertEqual(len(non_empty), 3, "Should have 3 unique lines")

    def test_output_file(self):
        """Test writing to output file"""
        input_file = os.path.join(self.temp_dir.name, "input.txt")
        output_file = os.path.join(self.temp_dir.name, "output.txt")

        with open(input_file, "w") as f:
            f.write("apple\nbanana\napple\n")

        self.remover.deduplicate_file(input_file, output_file)

        self.assertTrue(os.path.exists(output_file), "Output file should be created")
        with open(output_file, "r") as f:
            content = f.read()
        self.assertEqual(content.count("\n"), 2, "Output should have 2 lines")


class TestIntegration(unittest.TestCase):
    """Integration tests"""

    def setUp(self):
        """Setup test environment"""
        self.temp_dir = tempfile.TemporaryDirectory()

    def tearDown(self):
        """Cleanup"""
        self.temp_dir.cleanup()

    def test_directory_scan(self):
        """Test scanning a directory"""
        # Create nested structure
        subdir = os.path.join(self.temp_dir.name, "subdir")
        os.makedirs(subdir)

        # Create files
        with open(os.path.join(self.temp_dir.name, "file1.txt"), "w") as f:
            f.write("content")
        with open(os.path.join(subdir, "file2.txt"), "w") as f:
            f.write("content")

        finder = FileDuplicateFinder()
        finder.scan_directory(self.temp_dir.name)

        duplicates = finder.find_duplicates()
        self.assertEqual(len(duplicates), 1, "Should find duplicate group")


def run_tests():
    """Run all tests"""
    unittest.main(argv=[""], verbosity=2, exit=False)


if __name__ == "__main__":
    run_tests()
