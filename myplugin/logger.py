# -*- coding: utf-8 -*-
"""
Custom logging system for myplugin.

Usage::

    from myplugin.logger import get_logger
    log = get_logger()
    log.info("Plugin started")
    log.debug("Debug details: %s", some_var)
    log.warning("Something unexpected")
    log.error("Something failed", exc_info=True)
"""

import logging
import os
import sys
import traceback

# ---------------------------------------------------------------------------
# Log-level aliases
# ---------------------------------------------------------------------------
LOG_LEVELS = {
    "STANDARD": logging.INFO,
    "DEBUG": logging.DEBUG,
    "ERRORS": logging.ERROR,
    "WARNING": logging.WARNING,
    "CRITICAL": logging.CRITICAL,
}

# Default log path: overridable via environment variable MYPLUGIN_LOG
_DEFAULT_LOG_PATH = os.path.expanduser("~/.kadas/myplugin.log")


class _CriticalFileHandler(logging.FileHandler):
    """FileHandler that appends a full stack-trace for CRITICAL records."""

    def emit(self, record: logging.LogRecord) -> None:
        if record.levelno >= logging.CRITICAL and record.exc_info:
            record.msg = (
                f"{record.msg}\n"
                f"{''.join(traceback.format_exception(*record.exc_info))}"
            )
        super().emit(record)


def get_logger(
    name: str = "myplugin",
    level: str = "STANDARD",
    log_to_console: bool = False,
) -> logging.Logger:
    """Return a configured logger for the plugin.

    The logger writes to a file at ``$MYPLUGIN_LOG`` (env) or
    ``~/.kadas/myplugin.log``.  A full stack trace is automatically appended
    for CRITICAL log records.

    :param name: Logger name (default ``"myplugin"``).
    :param level: One of ``"STANDARD"`` (INFO), ``"DEBUG"``, ``"ERRORS"``,
        ``"WARNING"``, ``"CRITICAL"`` (default ``"STANDARD"``).
    :param log_to_console: If *True*, also write to stdout (useful during dev).
    :returns: Configured :class:`logging.Logger` instance.

    Example::

        log = get_logger(level="DEBUG", log_to_console=True)
        log.debug("Initialising plugin …")
    """
    log_path = os.environ.get("MYPLUGIN_LOG", _DEFAULT_LOG_PATH)
    log_dir = os.path.dirname(log_path)

    # Make sure the log directory exists
    try:
        if log_dir:
            os.makedirs(log_dir, exist_ok=True)
    except OSError:
        pass  # Non-fatal: we'll lose file logging but won't crash

    logger = logging.getLogger(name)
    logger.propagate = False  # Prevent double-logging from the root logger

    # Remove any handlers that were added in a previous call (e.g. reload)
    for handler in list(logger.handlers):
        logger.removeHandler(handler)

    # ------------------------------------------------------------------
    # File handler (with CRITICAL stack-trace support)
    # ------------------------------------------------------------------
    try:
        fh = _CriticalFileHandler(log_path, mode="a", encoding="utf-8")
        fmt = logging.Formatter(
            "%(asctime)s [%(levelname)-8s] %(name)s: %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        fh.setFormatter(fmt)
        logger.addHandler(fh)
    except OSError:
        pass  # File logging unavailable (e.g. read-only FS)

    # ------------------------------------------------------------------
    # Optional console handler (for development)
    # ------------------------------------------------------------------
    if log_to_console:
        ch = logging.StreamHandler(sys.stdout)
        fmt = logging.Formatter("[%(levelname)-8s] %(name)s: %(message)s")
        ch.setFormatter(fmt)
        logger.addHandler(ch)

    logger.setLevel(LOG_LEVELS.get(level.upper(), logging.INFO))
    logger.debug(
        "Logger '%s' initialised at level %s → %s",
        name, level.upper(), log_path,
    )
    return logger
