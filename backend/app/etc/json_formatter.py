import json
import logging


class JSONFormatter(logging.Formatter):
    """
    Custom JSON formatter for logging.
    Converts log records to JSON format.
    """

    def format(self, record: logging.LogRecord) -> str:
        # Create a dictionary with log record details
        log_record = {
            "level": record.levelname,
            "time": self.formatTime(record, self.datefmt),
            "name": record.name,
            "module": record.filename,
            "line": record.lineno,
            "function": record.funcName,
            "request_id": getattr(record, "request_id", "NO_REQUEST_ID"),
            "message": record.getMessage(),
        }

        # Add exception info if available
        if record.exc_info:
            log_record["exception"] = self.formatException(record.exc_info)

        # Return the JSON-formatted string
        return json.dumps(log_record, ensure_ascii=False)
