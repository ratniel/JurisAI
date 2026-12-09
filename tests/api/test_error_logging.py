import unittest

from pymongo.errors import OperationFailure, ServerSelectionTimeoutError

from src.api.error_logging import error_summary, redact_error_text, safe_error_diagnostics


class ErrorLoggingTests(unittest.TestCase):
    def test_redact_credentials_from_exception_text(self) -> None:
        text = "mongodb://alice:s3cret@db.example/app?token=abc123 password=plain-text"

        redacted = redact_error_text(text)

        self.assertNotIn("s3cret", redacted)
        self.assertNotIn("abc123", redacted)
        self.assertNotIn("plain-text", redacted)
        self.assertIn("mongodb://[REDACTED]@db.example/app", redacted)

        error_text = str(ServerSelectionTimeoutError(text))
        diagnostics = safe_error_diagnostics(ServerSelectionTimeoutError(error_text))
        self.assertNotIn("s3cret", diagnostics)
        self.assertNotIn("abc123", diagnostics)
        self.assertNotIn("plain-text", diagnostics)

    def test_error_summaries_distinguish_connection_auth_and_initialization(self) -> None:
        self.assertIn(
            "Cannot connect",
            error_summary(ServerSelectionTimeoutError("refused"), startup=True),
        )
        self.assertIn(
            "authentication failed",
            error_summary(OperationFailure("denied", 18), startup=True),
        )
        self.assertIn(
            "initialization failed",
            error_summary(RuntimeError("bad setup"), startup=True),
        )

    def test_diagnostics_hide_arbitrary_exception_text(self) -> None:
        error = RuntimeError("prompt body and password=secret")

        diagnostics = safe_error_diagnostics(error)

        self.assertIn("RuntimeError", diagnostics)
        self.assertNotIn("prompt body", diagnostics)
        self.assertNotIn("secret", diagnostics)
