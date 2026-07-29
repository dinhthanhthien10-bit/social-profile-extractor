import logging
import time
import json
import os

from flask import Flask, jsonify, g
from werkzeug.exceptions import HTTPException

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(name)s  %(levelname)s  %(message)s",
)

logger = logging.getLogger(__name__)


def create_app():
    app = Flask(__name__)

    secret_key = os.environ.get("SECRET_KEY")
    if secret_key:
        app.config["SECRET_KEY"] = secret_key
    else:
        logger.warning(
            "SECRET_KEY not set in environment. Using insecure default. "
            "Set SECRET_KEY in .env before deploying to production."
        )

    # --- Timing hooks ---------------------------------------------------

    @app.before_request
    def _start_timer():
        g.start_time = time.monotonic()

    @app.after_request
    def _inject_timing(response):
        """Inject response_time_ms only into successful JSON responses."""
        if response.content_type == "application/json":
            body = response.get_json(silent=True)
            if isinstance(body, dict) and body.get("success") is True:
                elapsed_ms = int(round((time.monotonic() - g.start_time) * 1000))
                body["meta"] = body.get("meta") or {}
                body["meta"]["response_time_ms"] = elapsed_ms
                response.data = json.dumps(body)
        return response

    # --- Error handlers -------------------------------------------------

    from app.utils.errors import AppError

    @app.errorhandler(AppError)
    def _handle_app_error(exc: AppError):
        if exc.http_status >= 500:
            logger.error(
                "Application error [%s]: %s", exc.error_code, exc.message
            )
        else:
            logger.warning(
                "Client error [%s]: %s", exc.error_code, exc.message
            )
        response = jsonify({
            "success": False,
            "error": {
                "code": exc.error_code,
                "message": exc.message,
            },
        })
        response.status_code = exc.http_status
        return response

    @app.errorhandler(HTTPException)
    def _handle_http_exception(exc: HTTPException):
        """Convert all Flask/Werkzeug HTTP errors to JSON (no HTML pages)."""
        logger.warning("HTTP %d: %s", exc.code, exc.description)
        response = jsonify({
            "success": False,
            "error": {
                "code": f"HTTP_{exc.code}",
                "message": exc.description,
            },
        })
        response.status_code = exc.code
        return response

    @app.errorhandler(Exception)
    def _handle_unexpected(exc: Exception):
        """Catch-all for unhandled exceptions. Logs full traceback."""
        logger.exception("Unexpected error: %s", exc)
        response = jsonify({
            "success": False,
            "error": {
                "code": "INTERNAL_ERROR",
                "message": "An unexpected error occurred.",
            },
        })
        response.status_code = 500
        return response

    # --- Blueprints -----------------------------------------------------

    from app.api.extract import bp as api_bp
    app.register_blueprint(api_bp)

    # --- Core routes ----------------------------------------------------

    @app.route("/health", methods=["GET"])
    def health():
        return jsonify({"status": "ok"})

    return app
