import argparse
import fnmatch
import os
import sys
from collections.abc import Iterator


def find_files(suffix: str, path: str) -> Iterator[str]:
    """
    Find all files whose name matches a pattern, in a path and all of its
    subdirectories, at any depth.

    Links to directories are not followed, so a link that points back to a
    parent directory cannot make the search loop forever.

    Args:
        suffix: A shell-style pattern for the file name. Example: "*.log".
        path: The directory to search.
    Yields:
        The path of each matching file.
    Raises:
        TypeError: If path is not a str, bytes or os.PathLike object.
        FileNotFoundError: If path does not exist.
    """
    with os.scandir(os.fspath(path)) as entries:
        for entry in entries:
            if entry.is_dir(follow_symlinks=False):
                yield from find_files(suffix, entry.path)
            elif entry.is_file() and fnmatch.fnmatch(entry.name, suffix):
                yield entry.path


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Find all files with a given suffix in a path "
                    "and its subdirectories."
    )
    parser.add_argument(
        "suffix", type=str,
        help='The suffix of the files to find. Quote it: "*.pdf"'
    )
    parser.add_argument("path", type=str, help="The path to search for files.")
    args = parser.parse_args()

    try:
        for file in find_files(args.suffix, args.path):
            print(file)
    except FileNotFoundError:
        sys.exit(f"Error: path not found: {args.path}")


if __name__ == "__main__":
    main()
