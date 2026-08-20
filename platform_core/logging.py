"""JSON structured logging used by all pipeline entry points."""
import json
import logging
import sys
from datetime import datetime, timezone


def configure_logging() -> logging.Logger:
    logger = logging.getLogger("customer360")
    if logger.handlers:
        return logger
    handler = logging.StreamHandler(sys.stdout)
    class JsonFormatter(logging.Formatter):
        def format(self, record: logging.LogRecord) -> str:
            return json.dumps({"timestamp": datetime.now(timezone.utc).isoformat(), "level": record.levelname, "logger": record.name, "message": record.getMessage()})
    handler.setFormatter(JsonFormatter())
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    return logger

logger = configure_logging()
