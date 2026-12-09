# API Error Logging

The chat API logs startup, unexpected request, and background workflow failures.
Each failure has a short summary before its diagnostic details.

MongoDB connection failures ask you to check the service and URI.
MongoDB authentication failures ask you to check the configured credentials.
Other startup failures use an initialization summary.

Diagnostics include the exception type and safe stack frame names.
MongoDB exception text is redacted before it is logged.
Other exception text is not logged because it can contain chat content.
Background failures keep the run ID and session ID.
Request failures keep a safe `X-Request-ID` value when the caller sends one.
The API saves and streams the safe summary for failed runs.

This logging covers API startup, unhandled API request errors, and background chat runs.
It does not cover every error in scripts, ingestion jobs, or server shutdown.
Uvicorn may also report that application startup failed after a startup error.
That report contains only a generic error raised by the API.
