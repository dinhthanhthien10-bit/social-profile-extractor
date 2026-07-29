"""Custom application exceptions.

No Flask imports. Safe to import from scrapers, services, and routes.

Each exception carries:
  - http_status  : the HTTP status code to return
  - error_code   : machine-readable constant string (used in JSON response)
  - message      : human-readable description
"""


class AppError(Exception):
    """Base class for all application-level errors."""

    http_status: int = 500
    error_code: str = "INTERNAL_ERROR"

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class InvalidRequestError(AppError):
    """Raised when the client sends a bad or unsupported request (HTTP 400)."""

    http_status = 400
    error_code = "INVALID_REQUEST"


class ProfileNotFoundError(AppError):
    """Raised when the requested profile does not exist on the platform (HTTP 404)."""

    http_status = 404
    error_code = "PROFILE_NOT_FOUND"


class UpstreamTimeoutError(AppError):
    """Raised when the upstream platform does not respond in time (HTTP 504)."""

    http_status = 504
    error_code = "UPSTREAM_TIMEOUT"


class RateLimitedError(AppError):
    """Raised when the upstream platform returns a rate-limit response (HTTP 429)."""

    http_status = 429
    error_code = "RATE_LIMITED"
