import os
import tempfile
import unittest

from exercises.find_path.app.find_files import find_files


class TestFindFiles(unittest.TestCase):
    def setUp(self):
        # Create a temporary directory and some files for testing.
        self.tempdir = tempfile.TemporaryDirectory()
        self.dirpath = self.tempdir.name
        self.filepaths = [
            os.path.join(self.dirpath, "file1.txt"),
            os.path.join(self.dirpath, "file2.log"),
            os.path.join(self.dirpath, "subdir1", "file3.log"),
            os.path.join(self.dirpath, "subdir1", "file4.txt"),
            os.path.join(self.dirpath, "subdir2", "file5.log"),
        ]
        os.makedirs(os.path.join(self.dirpath, "subdir1"))
        os.makedirs(os.path.join(self.dirpath, "subdir2"))
        for filepath in self.filepaths:
            with open(filepath, "w") as f:
                f.write("test")

    def tearDown(self):
        # Clean up the temporary directory and files.
        self.tempdir.cleanup()

    def test_positive(self):
        result = sorted(find_files("*.log", self.dirpath))
        expected = sorted([
            os.path.join(self.dirpath, "file2.log"),
            os.path.join(self.dirpath, "subdir1", "file3.log"),
            os.path.join(self.dirpath, "subdir2", "file5.log"),
        ])
        self.assertEqual(result, expected)

    def test_without_matching(self):
        # Test that the function returns an empty list for a directory without matching files.
        result = list(find_files("*.pdf", self.dirpath))
        expected = []
        self.assertEqual(result, expected)
    
    def test_empty_suffix(self):
        # An empty pattern matches no file name.
        result = list(find_files('', self.dirpath))
        expected = []
        self.assertEqual(result, expected)

    def test_not_found_path(self):
        # Test with an invalid path.
        with self.assertRaises(FileNotFoundError):
            list(find_files(".txt", "/invalid/path"))

    def test_invalid_path(self):
        # A path that is not str, bytes or os.PathLike is rejected the same
        # way on every OS (on Linux, os.scandir would read 123 as a file
        # descriptor and raise OSError instead).
        with self.assertRaises(TypeError):
            list(find_files('.txt', 123))

    def test_does_not_follow_directory_symlinks(self):
        # A link from a subdirectory back to the root would make the search
        # loop forever if links to directories were followed.
        link = os.path.join(self.dirpath, "subdir1", "loop")
        try:
            os.symlink(self.dirpath, link, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("this OS or user cannot create symbolic links")

        result = sorted(find_files("*.log", self.dirpath))
        expected = sorted([
            os.path.join(self.dirpath, "file2.log"),
            os.path.join(self.dirpath, "subdir1", "file3.log"),
            os.path.join(self.dirpath, "subdir2", "file5.log"),
        ])
        self.assertEqual(result, expected)


if __name__ == "__main__":
    unittest.main()
