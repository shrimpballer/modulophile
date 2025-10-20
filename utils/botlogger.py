import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path



class BotLogger:
    """A configurable logging utility for Discord bots.

    Notes:
    - `path` is the path to the logfile (optional). If provided, parent directories
      will be created.
    - `console_level` and `file_level` accept strings (case-insensitive) or integers.
      Invalid values fall back to safe defaults and emit a stderr warning instead of
      raising.
    """

    def __init__(
        self,
        name: str = "modulophile",
        path: Path | None = None,
        console_level: str | int = "INFO",
        file_level: str | int = "DEBUG",
        max_bytes: int = 32 * (1024**2),  # 32 MB
        backup_count: int = 5,
        fmt: str | None = None,
    ):
        self.logger = logging.getLogger(name)
        # Capture everything at logger level, handlers will filter
        self.logger.setLevel(logging.DEBUG)

        # Clear existing handlers to avoid duplicate logs on re-imports
        self.logger.handlers.clear()

        def _to_level(value: str | int, default: int) -> int:
            lookup_table: dict[str, int] = {
                "info": logging.INFO,
                "debug": logging.DEBUG,
                "warning": logging.WARNING,
                "error": logging.ERROR,
                "critical": logging.CRITICAL,
                "trace": 5,  # Custom level below DEBUG
                }
            if isinstance(value, int):
                return value
            if isinstance(value, str):
                level = lookup_table.get(value.lower())
                if level is not None:
                    return level
            print(
                f"Warning: invalid log level type {type(value)!r}; using {logging.getLevelName(default)}",
                file=sys.stderr,
            )
            return default

        console_fmt = logging.Formatter(
            fmt or "[{asctime}] {levelname} {name}: {message}",
            datefmt="%H:%M:%S",
            style="{",
        )

        file_fmt = logging.Formatter(
            fmt
            or "[{asctime}] {levelname} {name}: {message}\n"
            "Module: {module}\nFunction: {funcName}\nLine: {lineno}\n",
            datefmt="%Y-%m-%d %H:%M:%S",
            style="{",
        )

        console = logging.StreamHandler(sys.stdout)
        console.setLevel(_to_level(console_level, logging.INFO))
        console.setFormatter(console_fmt)
        self.logger.addHandler(console)

        if path:
            path = Path(path)
            # Create parent directories and ensure the file exists so users
            # don't need to create them manually.
            try:
                path.parent.mkdir(parents=True, exist_ok=True)
                # Touch the file (create if not exists)
                if not path.exists():
                    path.touch(mode=0o600)
            except Exception as e:
                # If we can't create dirs or file, fall back to console-only logging
                print(f"Warning: failed to prepare log file {path}: {e}", file=sys.stderr)
            try:
                file_handler = RotatingFileHandler(
                    path, maxBytes=max_bytes, backupCount=backup_count, encoding="utf-8"
                )
                file_handler.setLevel(_to_level(file_level, logging.DEBUG))
                file_handler.setFormatter(file_fmt)
                self.logger.addHandler(file_handler)
            except Exception as e:
                print(f"Warning: failed to attach file handler for {path}: {e}", file=sys.stderr)

    def __getattr__(self, name: str):
        """Delegate unknown attributes to the logger instance."""
        return getattr(self.logger, name)

    @classmethod
    def from_config(cls, config: dict) -> "BotLogger":
        """Create a logger instance from a config dictionary."""
        log_config = config.get("bot", {}).get("logging", {})
        return cls(
            name=log_config.get("name", "modulophile"),
            path=Path(log_config.get("path", "logs/bot.log")),
            console_level=log_config.get("console_level", "INFO"),
            file_level=log_config.get("file_level", "DEBUG"),
            max_bytes=log_config.get("max_bytes", 32 * (1024**2)),
            backup_count=log_config.get("backup_count", 5),
            fmt=log_config.get("format"),
        )


# Default logger instance (console-only by default)
logger = BotLogger().logger
