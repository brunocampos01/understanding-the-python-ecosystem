import sys

# Keep in step with python_version in the Pipfile
REQUIRED_PYTHON = (3, 11)


def check_python_version(required: tuple) -> None:
    found = sys.version_info[:2]

    if found < required:
        raise SystemExit(
            "This project requires Python {}.{}+. Found: Python {}"
            .format(*required, sys.version)
        )

    print("Python Version: {}".format(sys.version))
    print("Development environment passes all tests!")


def main():
    check_python_version(REQUIRED_PYTHON)


if __name__ == "__main__":
    main()
