# Social Profile Extractor API

Extract public profile data from social platforms via a single REST endpoint.

**Current platforms:** GitHub  
**Stack:** Python 3.11 · Flask · requests · BeautifulSoup4

---

## Quickstart (60 seconds)

```bash
# 1. Install
pip install -r requirements.txt

# 2. Run
python run.py

# 3. Test
curl "http://localhost:5000/api/v1/extract?platform=github&username=torvalds"
```

That's it. You will receive a JSON profile in response.

---

## Local Setup

**Requirements:** Python 3.11+

```bash
# Clone and enter the project
cd social-profile-extractor

# (Optional) create a virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS / Linux

# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp .env.example .env

# Start development server
python run.py
```

Server starts at `http://localhost:5000`.

---

## Endpoints at a Glance

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/health` | Health check |
| `GET` | `/api/v1/platforms` | List supported platforms |
| `GET` | `/api/v1/extract` | Extract a public profile |

Full reference → [`docs/api.md`](docs/api.md)  
Code examples → [`docs/examples.md`](docs/examples.md)

---

## Example Response

```json
{
  "success": true,
  "platform": "github",
  "data": {
    "username": "torvalds",
    "name": "Linus Torvalds",
    "bio": null,
    "company": "Linux Foundation",
    "location": "Portland, OR",
    "avatar_url": "https://avatars.githubusercontent.com/u/1024025?v=4",
    "followers": "314k",
    "following": 0,
    "public_repos": 12,
    "profile_url": "https://github.com/torvalds"
  },
  "meta": {
    "cached": false,
    "response_time_ms": 312
  }
}
```

---

## Error Response

All errors follow the same shape — no HTML pages, ever.

```json
{
  "success": false,
  "error": {
    "code": "PROFILE_NOT_FOUND",
    "message": "Profile 'nobody' not found on github"
  }
}
```

---

## RapidAPI

This API is published on RapidAPI as **Social Profile Extractor API**.  
Replace `localhost:5000` with the RapidAPI proxy host and add your key header.  
See [`docs/examples.md`](docs/examples.md#rapidapi) for the complete RapidAPI snippet.

---

## License

Public data only. No login bypass, no CAPTCHA solving, no private data.
