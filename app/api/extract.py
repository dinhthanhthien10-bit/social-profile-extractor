import logging
from flask import Blueprint, jsonify, request
from app.scrapers.github import check_github_exists, extract_github_profile
from app.utils.errors import InvalidRequestError, ProfileNotFoundError

logger = logging.getLogger(__name__)

bp = Blueprint("api", __name__, url_prefix="/api/v1")

_SUPPORTED_PLATFORMS = ["github"]


@bp.route("/platforms", methods=["GET"])
def platforms():
    return jsonify({"success": True, "platforms": _SUPPORTED_PLATFORMS})


@bp.route("/extract", methods=["GET"])
def extract():
    platform = request.args.get("platform", "").strip().lower()
    username = request.args.get("username", "").strip()

    if not platform:
        raise InvalidRequestError("'platform' query parameter is required")

    if not username:
        raise InvalidRequestError("'username' query parameter is required")

    if platform not in _SUPPORTED_PLATFORMS:
        raise InvalidRequestError(
            f"Unsupported platform '{platform}'. Supported: {_SUPPORTED_PLATFORMS}"
        )

    if platform == "github":
        data = extract_github_profile(username)
    else:
        data = None  # unreachable today; guards future platform additions

    if data is None:
        raise ProfileNotFoundError(
            f"Profile '{username}' not found on {platform}"
        )

    logger.info("Extraction success: platform=%s username=%s", platform, username)
    return jsonify({
        "success": True,
        "platform": platform,
        "data": data,
        "meta": {"cached": False},
    })


@bp.route("/exists", methods=["GET"])
def exists():
    platform = request.args.get("platform", "").strip().lower()
    username = request.args.get("username", "").strip()

    if not platform:
        raise InvalidRequestError("'platform' query parameter is required")

    if not username:
        raise InvalidRequestError("'username' query parameter is required")

    if platform not in _SUPPORTED_PLATFORMS:
        raise InvalidRequestError(
            f"Unsupported platform '{platform}'. Supported: {_SUPPORTED_PLATFORMS}"
        )

    if platform == "github":
        account_exists = check_github_exists(username)
    else:
        account_exists = False  # unreachable today; guards future platform additions

    logger.info(
        "Exists check: platform=%s username=%s exists=%s",
        platform, username, account_exists,
    )
    return jsonify({
        "success": True,
        "platform": platform,
        "username": username,
        "exists": account_exists,
    })
