from time import sleep


print("This is my file to demonstrate best practices.\n")


def process_data(data: str) -> str:
    """Example function with docstrings and type annotations.

    This file demonstrates best practices for writing a Python file
    using main().

    Args:
        data: The data to process.

    Returns:
        The modified data.
    """
    print("Beginning data processing...")
    modified_data = data + " that has been modified"
    sleep(3)
    print("Data processing finished.")

    return modified_data


def read_data_from_web() -> str:
    print("Reading data from the Web")
    data = "Data from the web"

    return data


def write_data_to_database(data: str) -> None:
    print("Writing data to a database")
    print(data)


def main() -> None:
    data = read_data_from_web()
    modified_data = process_data(data)
    write_data_to_database(modified_data)


if __name__ == "__main__":
    # execute only if run as a script
    main()
