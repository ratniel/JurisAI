from __future__ import annotations

import re
import traceback

from pymongo.errors import (
    AutoReconnect,
    ConnectionFailure,
    OperationFailure,
    ServerSelectionTimeoutError,
)

_URI_CREDENTIALS = re.compile(r"(mongodb(?:\+srv)?://)[^/@\s]+@", re.IGNORECASE)
_SECRET_PARAMETERS = re.compile(
    r"(?i)(password|passwd|token|api[_-]?key|secret)=([^&\s;,]+)"
)


def redact_error_text(text: str) -> str:
    text = _URI_CREDENTIALS.sub(r"\1[REDACTED]@", text)
    return _SECRET_PARAMETERS.sub(r"\1=[REDACTED]", text)


def error_summary(error: Exception, *, startup: bool = False) -> str:
    if isinstance(error, OperationFailure) and error.code == 18:
        return "MongoDB authentication failed; check the configured database credentials."
    if isinstance(error, (ServerSelectionTimeoutError, AutoReconnect, ConnectionFailure)):
        return "Cannot connect to MongoDB; check that the service is running and the URI is correct."
    if startup:
        return "Chat API initialization failed; check the server diagnostics."
    return "Unexpected chat failure."


def safe_error_diagnostics(error: Exception) -> str:
    frames = traceback.extract_tb(error.__traceback__)
    stack = " <- ".join(f"{frame.name}:{frame.lineno}" for frame in frames[-8:])
    details = type(error).__name__
    if isinstance(error, (ServerSelectionTimeoutError, AutoReconnect, ConnectionFailure)):
        details += f": {redact_error_text(str(error))[:500]}"
    return f"{details}; stack={stack or 'unavailable'}"
