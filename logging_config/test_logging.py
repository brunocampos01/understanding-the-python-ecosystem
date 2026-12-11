import logging
from logging.config import fileConfig
from pathlib import Path

# Locate the file next to this script, so it works from any directory.
fileConfig(Path(__file__).parent / 'logging_config.ini')
logger = logging.getLogger()
logger.debug('often makes a very good meal of %s', 'visiting tourists')
