import logging
import requests

logger = logging.getLogger(__name__)

_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/125.0.0.0 Safari/537.36"
)
_TIMEOUT = 5  # seconds

_session = requests.Session()
_session.headers.update({"User-Agent": _USER_AGENT})


def get(url: str) -> requests.Response:
    """Perform a GET request using the shared session.

    Logs the request and response status.
    Raises requests.RequestException on network failure (caller handles it).
    """
    logger.info("GET %s", url)
    response = _session.get(url, timeout=_TIMEOUT)
    logger.info("GET %s -> %d", url, response.status_code)
    return response


def head(url: str) -> requests.Response:
    """Perform a HEAD request using the shared session.

    Identical headers and timeout as get(), but downloads no body.
    Use for existence checks to save bandwidth.
    Raises requests.RequestException on network failure (caller handles it).
    """
    logger.info("HEAD %s", url)
    response = _session.head(url, timeout=_TIMEOUT, allow_redirects=True)
    logger.info("HEAD %s -> %d", url, response.status_code)
    return response
