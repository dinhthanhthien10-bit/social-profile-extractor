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
# followers is a large number or a string like '314k' — must not be None
assert profile["followers"] is not None, "followers must not be None"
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
    "following", "public_repos", "profile_url",
}
assert required_keys == set(profile.keys()), (
    f"Key mismatch. Expected: {required_keys}\nGot: {set(profile.keys())}"
)
print("✓ All 10 required keys are present in the response")
