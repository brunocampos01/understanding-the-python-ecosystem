"""
Choose which config module to load at runtime.

    python config_files/dynamic_loading/main.py
        -> loads config.py (host = TEST)

    CONFIG_MODULE=setting.config python config_files/dynamic_loading/main.py
        -> loads setting/config.py (host = localhost)
"""
import importlib
import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

CONFIG_MODULE = os.environ.get('CONFIG_MODULE', 'config')
config = importlib.import_module(CONFIG_MODULE)


def connect_db(dbname):
    # Imported here so the rest of the example runs without the
    # third-party driver installed (pip install pymysql).
    import pymysql

    if dbname != config.DATABASE_CONFIG['dbname']:
        raise ValueError("Could not find DB with given name")

    conn = pymysql.connect(host=config.DATABASE_CONFIG['host'],
                           user=config.DATABASE_CONFIG['user'],
                           password=config.DATABASE_CONFIG['password'],
                           db=config.DATABASE_CONFIG['dbname'],
                           port=config.DATABASE_CONFIG['port'])
    return conn


if __name__ == '__main__':
    print(BASE_DIR)
    print(f"Loaded '{CONFIG_MODULE}': host = {config.DATABASE_CONFIG['host']}")

    # Needs pymysql and a running MySQL server:
    # connect_db('company')
