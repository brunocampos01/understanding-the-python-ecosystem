"""
Select a configuration class by environment name.

Run from the repository root:
    python -m config_files.config_by_environment.main prod

Or choose the environment with a variable:
    APP_ENV=test python -m config_files.config_by_environment.main
"""
import os
import sys

from config_files.config_by_environment.config import (
    Config,
    DevelopmentConfig,
    ProductionConfig,
    TestConfig,
)

CONFIGS = {
    'dev': DevelopmentConfig,
    'test': TestConfig,
    'prod': ProductionConfig,
}


def get_config(env: str) -> type[Config]:
    try:
        return CONFIGS[env]
    except KeyError:
        raise ValueError(
            f'Invalid environment name: {env!r}. '
            f'Use one of: {", ".join(CONFIGS)}'
        ) from None


if __name__ == '__main__':
    env = sys.argv[1] if len(sys.argv) > 1 else os.environ.get('APP_ENV', 'dev')
    config = get_config(env)

    # A web framework loads the selected class. For example, in Flask:
    #     app.config.from_object(config)
    print(f'Selected: {config.__name__} (DEBUG={config.DEBUG})')
