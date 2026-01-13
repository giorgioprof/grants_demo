import contextvars

# Context variable for the request ID
request_id_context = contextvars.ContextVar("request_id", default=None)
