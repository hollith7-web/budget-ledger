"""Opt-in command diagnostics for the CLI."""
import argparse
import logging
from collections.abc import Callable
from functools import wraps
from time import perf_counter

logger = logging.getLogger("budget_app")
Command = Callable[[argparse.Namespace], int]


def log_execution(function: Command) -> Command:
    @wraps(function)
    def wrapped(args: argparse.Namespace) -> int:
        name = args.handler.__name__
        logger.debug("start command=%s", name)
        try:
            result = function(args)
        except (Exception, KeyboardInterrupt) as error:
            logger.debug("failed command=%s error=%s reason=%r", name, type(error).__name__, str(error))
            raise
        logger.debug("complete command=%s code=%d", name, result)
        return result

    return wrapped


def measure_time(function: Command) -> Command:
    @wraps(function)
    def wrapped(args: argparse.Namespace) -> int:
        start = perf_counter()
        try:
            return function(args)
        finally:
            logger.debug("timing command=%s elapsed_ms=%.3f", args.handler.__name__, (perf_counter() - start) * 1000)

    return wrapped
