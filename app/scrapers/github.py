import logging
import requests
from bs4 import BeautifulSoup
from app.services import http_client
from app.services.http_client import head as _head
from app.utils.errors import InvalidRequestError, RateLimitedError, UpstreamTimeoutError

logger = logging.getLogger(__name__)

_BASE_URL = "https://github.com"


def _text(node) -> str | None:
    """Return stripped text from a BS4 node, or None if node is absent or empty."""
    if node is None:
        return None
    value = node.get_text(strip=True)
    return value if value else None


def _parse_count(anchor) -> str | None:
    """Return the raw count string from an anchor tag (e.g. '314k', '1.2m').

    Returns None if anchor is absent.
    Used to capture the original display text before numeric conversion.
    """
    if anchor is None:
        return None
    return anchor.get_text(separator=" ", strip=True).split()[0]


def parse_number(text: str | None) -> int:
    """Convert a human-readable count string to an integer.

    Handles:
      - Plain integers: '1000' → 1000
      - Comma-separated: '1,234' → 1234
      - 'k' suffix: '314k' → 314000
      - 'm' suffix: '1.2m' → 1200000
    Returns 0 on empty input, None, or any unrecognised format.
    """
    if not text:
        return 0
    text = text.strip().lower().replace(",", "")
    try:
        if text.endswith("k"):
            return int(float(text[:-1]) * 1_000)
        if text.endswith("m"):
            return int(float(text[:-1]) * 1_000_000)
        return int(float(text))
    except (ValueError, AttributeError):
        return 0


def extract_github_profile(username: str) -> dict | None:
    """Extract public profile data from a GitHub user page.

    Returns a normalized dict on success.
    Returns None if the profile is not found (HTTP 404).
    Raises AppError subclasses on network or upstream failures.
    """
    url = f"{_BASE_URL}/{username}"
    logger.info("Scraping GitHub profile: %s", url)

    try:
        response = http_client.get(url)
    except requests.Timeout:
        logger.error("Timeout scraping GitHub profile: %s", url)
        raise UpstreamTimeoutError(f"GitHub did not respond in time for '{username}'")
    except requests.RequestException as exc:
        logger.error("Network error scraping GitHub profile %s: %s", url, exc)
        raise InvalidRequestError(f"Could not reach GitHub: {exc}")

    if response.status_code == 404:
        logger.warning("GitHub profile not found: %s", username)
        return None

    if response.status_code == 429:
        logger.warning("GitHub rate limit hit for: %s", username)
        raise RateLimitedError(f"GitHub is rate-limiting requests for '{username}'")

    if response.status_code != 200:
        logger.warning("Unexpected status %d for %s", response.status_code, url)
        raise InvalidRequestError(
            f"GitHub returned unexpected status {response.status_code} for '{username}'"
        )

    soup = BeautifulSoup(response.text, "html.parser")

    # Display name and login
    name_node = soup.select_one("span.p-name")
    login_node = soup.select_one("span.p-nickname")

    # Bio — the div exists but has hidden="hidden" when empty
    bio_node = soup.select_one("div.p-note")

    # Company and location (vcard-details list items)
    company_node = soup.select_one("span.p-org")
    location_node = soup.select_one("span.p-label")

    # Avatar: itemprop="image" anchor contains the full-size avatar img
    avatar_anchor = soup.select_one("a[itemprop='image']")
    avatar_url = None
    if avatar_anchor:
        img = avatar_anchor.select_one("img")
        if img:
            avatar_url = img.get("src")

    # Followers and following counts
    followers_anchor = soup.select_one("a[href$='?tab=followers']")
    following_anchor = soup.select_one("a[href$='?tab=following']")

    # Public repos count from the Repositories tab link
    repos_anchor = soup.select_one("a[href$='?tab=repositories']")
    repos_count = None
    if repos_anchor:
        # Tab text is e.g. "Repositories\n    12" — last token is the count
        parts = repos_anchor.get_text(separator=" ", strip=True).split()
        if len(parts) >= 2:
            try:
                repos_count = int(parts[-1])
            except ValueError:
                repos_count = None

    followers_text = _parse_count(followers_anchor)   # raw string: '314k'
    following_text = _parse_count(following_anchor)   # raw string: '10'

    profile = {
        "username": _text(login_node),
        "name": _text(name_node),
        "bio": _text(bio_node) or "",
        "company": _text(company_node),
        "location": _text(location_node),
        "avatar_url": avatar_url,
        "followers": parse_number(followers_text),
        "followers_text": followers_text or "",
        "following": parse_number(following_text),
        "public_repos": repos_count,
        "profile_url": url,
    }

    logger.info("GitHub profile scraped successfully: %s", username)
    return profile


def check_github_exists(username: str) -> bool:
    """Check whether a GitHub user account exists, using a HEAD request.

    Returns True  if the account exists (HTTP 200).
    Returns False if the account does not exist (HTTP 404).
    Raises AppError subclasses on network or upstream failures.

    Uses HEAD instead of GET to avoid downloading the page body,
    reducing bandwidth consumption by ~95%.
    """
    url = f"{_BASE_URL}/{username}"
    logger.info("HEAD check GitHub exists: %s", url)

    try:
        response = _head(url)
    except requests.Timeout:
        logger.error("Timeout on HEAD check for GitHub profile: %s", url)
        raise UpstreamTimeoutError(f"GitHub did not respond in time for '{username}'")
    except requests.RequestException as exc:
        logger.error("Network error on HEAD check %s: %s", url, exc)
        raise InvalidRequestError(f"Could not reach GitHub: {exc}")

    if response.status_code == 200:
        logger.info("GitHub profile exists: %s", username)
        return True

    if response.status_code == 404:
        logger.info("GitHub profile does not exist: %s", username)
        return False

    if response.status_code == 429:
        logger.warning("GitHub rate limit hit during HEAD check: %s", username)
        raise RateLimitedError(f"GitHub is rate-limiting requests for '{username}'")

    logger.warning("Unexpected status %d on HEAD check for %s", response.status_code, url)
    raise InvalidRequestError(
        f"GitHub returned unexpected status {response.status_code} for '{username}'"
    )
