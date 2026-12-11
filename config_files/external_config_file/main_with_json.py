import json
from pathlib import Path

# Locate the file next to this script, so it works from any directory.
CONFIG_FILE = Path(__file__).parent / 'config.json'

with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
    config = json.load(f)

secret_key = config['DEFAULT']['SECRET_KEY']    # 'secret-key-of-myapp'
ci_hook_url = config['CI']['HOOK_URL']  # 'web-hooking-url-from-ci-service'

# JSON keeps the value types: TEST_TIMEOUT is already an int
test_timeout = config['TEST']['TEST_TIMEOUT']  # 20

print(f'CI hook URL: {ci_hook_url}')
print(f'Test timeout: {test_timeout} seconds')
