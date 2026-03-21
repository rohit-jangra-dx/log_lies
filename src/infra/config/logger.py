import json
import logging
from logging.handlers import RotatingFileHandler


class EventFormatter(logging.Formatter):
    def format(self, record):
        event = record.getMessage().strip().upper()
        if not event.startswith("["):
            event = f"[{event}]"

        log = {
            "time": self.formatTime(record),
            "level": record.levelname,
            "event": event,
        }

        payload = getattr(record, "payload", None)
        if payload:
            log["payload"] = payload

        return json.dumps({"log": log})


def setup_logger():
    root = logging.getLogger()
    root.setLevel(logging.INFO)

    # rotating file handler
    file_handler = RotatingFileHandler(
        "lead_dispatcher.log", maxBytes=100000, backupCount=5
    )
    file_handler.setLevel(logging.INFO)

    # create a console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.DEBUG)

    # add a formatter and add it to the handlers
    formatter = EventFormatter()
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)

    # add the handlers to the root
    if not root.handlers:
        root.addHandler(file_handler)

        root.addHandler(console_handler)


def get_logger(name: str):
    logger = logging.getLogger(name)
    if not logging.getLogger().handlers:
        raise RuntimeError("Logger not configured. Call setup_logger() first.")
    return logger
