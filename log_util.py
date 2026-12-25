"""A small in-memory logger that is flushed to a file at the end of a run."""

import time

LOG_LINES: list[str] = []


def log(message: str) -> None:
    """Timestamp a message, print it and keep it for the next flush."""
    line = f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {message}"
    LOG_LINES.append(line)
    print(line)


def flush_log(path: str) -> None:
    """Append the collected lines to the file at path and clear them."""
    with open(path, "a") as f:
        for line in LOG_LINES:
            f.write(line + "\n")
    LOG_LINES.clear()
