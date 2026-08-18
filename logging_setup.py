from __future__ import annotations

import logging
from logging import Logger
from typing import Optional

from rich.logging import RichHandler

from .config import ProxyConfig


def setup_logging(cfg: ProxyConfig) -> Logger:
    logger = logging.getLogger("apm_proxy")

    # Set log level
    logger.setLevel(cfg.log_level)

    # Rich console handler
    console_handler = RichHandler(
        rich_tracebacks=True,
        markup=True,
        show_time=True,
        show_level=True,
        show_path=False,
    )
    console_handler.setLevel(cfg.log_level)

    # Format
    formatter = logging.Formatter("%(message)s")
    console_handler.setFormatter(formatter)

    logger.addHandler(console_handler)

    # Optional file logging
    if cfg.log_to_file and cfg.log_file:
        file_handler = logging.FileHandler(cfg.log_file)
        file_handler.setLevel(cfg.log_level)
        file_handler.setFormatter(logging.Formatter("[%(levelname)s] %(message)s"))
        logger.addHandler(file_handler)

    logger.propagate = False
    return logger
