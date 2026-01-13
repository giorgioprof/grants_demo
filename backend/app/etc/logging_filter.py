import logging

from app.etc.contexts import request_id_context


class RequestIDFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        # Inject request_id from the context if available
        record.request_id = request_id_context.get() or "NO_REQUEST_ID"
        return True
