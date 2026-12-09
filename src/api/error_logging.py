from __future__ import annotations

import traceback

from pymongo.errors import (
    AutoReconnect,
    ConnectionFailure,
    OperationFailure,
    ServerSelectionTimeoutError,
)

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
    return f"{type(error).__name__}; stack={stack or 'unavailable'}"
