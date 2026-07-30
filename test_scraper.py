"""
Phase 3 local test: verifies extract_github_profile imports and runs correctly.

Run from the project root:
    pip install -r requirements.txt
    python test_scraper.py
"""
import logging
import sys
import json
import os

# Configure logging to stdout so INFO messages are visible
logging.basicConfig(
    stream=sys.stdout,
    level=logging.INFO,
    format="%(asctime)s  %(name)s  %(levelname)s  %(message)s",
)

# Make the project root importable
sys.path.insert(0, os.path.dirname(__file__))

from app.scrapers.github import extract_github_profile

print("\n--- Test 1: known public profile (torvalds) ---")
profile = extract_github_profile("torvalds")
print(json.dumps(profile, indent=2))

assert profile is not None, "Expected a dict, got None"
assert profile["username"] is not None, "username must not be None"
assert profile["name"] is not None, "name must not be None"
assert profile["profile_url"] == "https://github.com/torvalds"
# bio must always be a string — empty string when not set, never None
assert isinstance(profile["bio"], str), f"bio must be str, got {type(profile['bio'])}"
# followers must be an integer (e.g. 314000), not a string like '314k'
assert isinstance(profile["followers"], int), f"followers must be int, got {type(profile['followers'])}"
assert profile["followers"] > 0, "torvalds should have followers > 0"
# followers_text keeps the original display string (e.g. '314k')
assert isinstance(profile["followers_text"], str), "followers_text must be str"
print(f"  followers      : {profile['followers']} (int)")
print(f"  followers_text : {profile['followers_text']} (raw)")
print(f"  bio            : {repr(profile['bio'])}")
print("\n✓ All assertions passed for torvalds")

print("\n--- Test 2: non-existent profile returns None ---")
missing = extract_github_profile("this-user-does-not-exist-xyzzy-99999")
print(f"Result for missing user: {missing}")
assert missing is None, f"Expected None for missing user, got {missing}"
print("✓ Missing profile correctly returned None")

print("\n--- Test 3: consistent keys regardless of profile completeness ---")
required_keys = {
    "username", "name", "bio", "company",
    "location", "avatar_url", "followers",
    "followers_text", "following", "public_repos", "profile_url",
}
assert required_keys == set(profile.keys()), (
    f"Key mismatch. Expected: {required_keys}\nGot: {set(profile.keys())}"
)
print("✓ All 11 required keys are present in the response")
