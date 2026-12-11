import configparser
from pathlib import Path

# Locate the file next to this script, so it works from any directory.
CONFIG_FILE = Path(__file__).parent / 'config.ini'

config = configparser.ConfigParser()

# read() ignores a missing file and returns the list of files it read,
# so check it to fail early instead of getting a KeyError later.
if not config.read(CONFIG_FILE):
    raise FileNotFoundError(f'Config file not found: {CONFIG_FILE}')

# Access values via bracket notation
secret_key = config['DEFAULT']['SECRET_KEY']    # 'secret-key-of-myapp'
ci_hook_url = config['CI']['HOOK_URL']  # 'web-hooking-url-from-ci-service'

# Alternative: access values via .get() method
secret_key_alt = config.get("DEFAULT", "SECRET_KEY")
ci_hook_url_alt = config.get('CI', 'HOOK_URL')

# Typed getters convert the text value
test_timeout = config.getint('TEST', 'TEST_TIMEOUT')  # 20

print(f'CI hook URL: {ci_hook_url}')
print(f'Test timeout: {test_timeout} seconds')
