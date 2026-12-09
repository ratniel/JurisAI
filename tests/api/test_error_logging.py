from pymongo.errors import OperationFailure, ServerSelectionTimeoutError

from src.api.error_logging import error_summary, redact_error_text, safe_error_diagnostics


def test_redact_credentials_from_exception_text() -> None:
    text = "mongodb://alice:s3cret@db.example/app?token=abc123 password=plain-text"

    redacted = redact_error_text(text)

    assert "s3cret" not in redacted
    assert "abc123" not in redacted
    assert "plain-text" not in redacted
    assert "mongodb://[REDACTED]@db.example/app" in redacted

    error_text = str(ServerSelectionTimeoutError(text))
    diagnostics = safe_error_diagnostics(ServerSelectionTimeoutError(error_text))
    assert "s3cret" not in diagnostics
    assert "abc123" not in diagnostics
    assert "plain-text" not in diagnostics


def test_error_summaries_distinguish_connection_auth_and_initialization() -> None:
    assert "Cannot connect" in error_summary(ServerSelectionTimeoutError("refused"), startup=True)
    assert "authentication failed" in error_summary(OperationFailure("denied", 18), startup=True)
    assert "initialization failed" in error_summary(RuntimeError("bad setup"), startup=True)


def test_diagnostics_hide_arbitrary_exception_text() -> None:
    error = RuntimeError("prompt body and password=secret")

    diagnostics = safe_error_diagnostics(error)

    assert "RuntimeError" in diagnostics
    assert "prompt body" not in diagnostics
    assert "secret" not in diagnostics
