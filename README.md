# Social Profile Extractor API

Extract clean, structured, and real-time public profile data from social platforms through a single REST endpoint. No proxies, captchas, IP bans, or HTML parsing required.

**Current platform:** GitHub  
**Tech stack:** Python 3.11 · Flask · requests · BeautifulSoup4

---

## Features

- Ultra-low latency JSON responses
- Clean structured data (no HTML parsing on the client side)
- Public data only
- Easy integration with web apps, mobile apps, CRM systems, and automation workflows
- Single endpoint architecture for all supported platforms

---

## Use Cases

### HR & Tech Recruiting
Fetch GitHub repositories, followers, bios, and profile metadata to automate candidate screening.

### CRM Data Enrichment
Keep customer and lead profiles updated with fresh public social data.

### Identity Verification
Verify developer identities or pre-fill onboarding forms in SaaS platforms and internal tools.

### Automation & AI Agents
Use structured JSON directly in workflows, AI agents, and no-code platforms.

---

## Installation

### Requirements
- Python 3.11+
- pip

### Clone the repository
```bash
git clone [https://github.com/your-username/social-profile-extractor.git](https://github.com/your-username/social-profile-extractor.git)
cd social-profile-extractor
```

### Create a virtual environment (optional)

**Windows**
```bash
python -m venv .venv
.venv\Scripts\activate
```

**macOS / Linux**
```bash
python -m venv .venv
source .venv/bin/activate
```

### Install dependencies
```bash
pip install -r requirements.txt
```

### Configure environment
```bash
cp .env.example .env
```

---

## Run the API

### Development
```bash
python run.py
```
Server starts at: `http://localhost:5000`

---

## Quick Test

```bash
curl "http://localhost:5000/api/v1/extract?platform=github&username=torvalds"
```

---

## API Overview

| Method | Path | Description |
|--------|------|-------------|
| `GET`  | `/health` | Health check |
| `GET`  | `/api/v1/platforms` | List supported platforms |
| `GET`  | `/api/v1/extract` | Extract a public profile |

---

## RapidAPI Integration

This API is also published and maintained on RapidAPI for scalable infrastructure. 

### Node.js (Axios)
```javascript
const axios = require('axios');

const options = {
  method: 'GET',
  url: '[https://social-profile-extractor.p.rapidapi.com/api/v1/extract](https://social-profile-extractor.p.rapidapi.com/api/v1/extract)',
  params: { platform: 'github', username: 'torvalds' },
  headers: {
    'X-RapidAPI-Key': 'YOUR_RAPIDAPI_KEY',
    'X-RapidAPI-Host': 'social-profile-extractor.p.rapidapi.com'
  }
};

try {
    const response = await axios.request(options);
    console.log(response.data);
} catch (error) {
    console.error(error);
}
```

### Python (Requests)
```python
import requests

url = "[https://social-profile-extractor.p.rapidapi.com/api/v1/extract](https://social-profile-extractor.p.rapidapi.com/api/v1/extract)"
querystring = {"platform":"github", "username":"torvalds"}

headers = {
    "X-RapidAPI-Key": "YOUR_RAPIDAPI_KEY",
    "X-RapidAPI-Host": "social-profile-extractor.p.rapidapi.com"
}

response = requests.get(url, headers=headers, params=querystring)
print(response.json())
```

---

## Data Responses

### Success Response Example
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
    "avatar_url": "[https://avatars.githubusercontent.com/u/1024025?v=4](https://avatars.githubusercontent.com/u/1024025?v=4)",
    "followers": "314k",
    "following": 0,
    "public_repos": 12,
    "profile_url": "[https://github.com/torvalds](https://github.com/torvalds)"
  },
  "meta": {
    "cached": false,
    "response_time_ms": 312
  }
}
```

### Error Response Example
All errors follow standard HTTP status codes and return a consistent JSON structure.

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

## License & Disclaimer

Public data only. No login bypass, no CAPTCHA solving, no private data extraction.