from loguru import logger
import sys


def get_logger():
    logger.remove()
    logger.add(
        sys.stdout,
        serialize=True,
        level="INFO"
    )
    return logger
