import logging
import requests
from bs4 import BeautifulSoup
from app.services import http_client
from app.utils.errors import InvalidRequestError, RateLimitedError, UpstreamTimeoutError

logger = logging.getLogger(__name__)

_BASE_URL = "https://github.com"


def _text(node) -> str | None:
    """Return stripped text from a BS4 node, or None if node is absent or empty."""
    if node is None:
        return None
    value = node.get_text(strip=True)
    return value if value else None


def _parse_count(anchor) -> int | None:
    """Parse a follower/following count from an anchor tag's text content.

    GitHub renders counts as e.g. '314k' inside the anchor. Returns the raw
    string (e.g. '314k') converted to int when purely numeric, otherwise
    returns the raw string so callers always get a value.
    Returns None if anchor is absent.
    """
    if anchor is None:
        return None
    raw = anchor.get_text(separator=" ", strip=True).split()[0]
    try:
        return int(raw)
    except ValueError:
        return raw  # e.g. '314k' — keep as string rather than drop the data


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

    profile = {
        "username": _text(login_node),
        "name": _text(name_node),
        "bio": _text(bio_node),
        "company": _text(company_node),
        "location": _text(location_node),
        "avatar_url": avatar_url,
        "followers": _parse_count(followers_anchor),
        "following": _parse_count(following_anchor),
        "public_repos": repos_count,
        "profile_url": url,
    }

    logger.info("GitHub profile scraped successfully: %s", username)
    return profile
