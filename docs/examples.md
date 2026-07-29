# Code Examples

All examples extract the public GitHub profile for `torvalds`.  
Replace `torvalds` with any public GitHub username.

---

## curl

```bash
curl "http://localhost:5000/api/v1/extract?platform=github&username=torvalds"
```

---

## Python (requests)

```python
import requests

url = "http://localhost:5000/api/v1/extract"
params = {"platform": "github", "username": "torvalds"}

response = requests.get(url, params=params)
data = response.json()

if data["success"]:
    profile = data["data"]
    print(profile["name"])        # Linus Torvalds
    print(profile["followers"])   # 314k
    print(profile["avatar_url"])
else:
    error = data["error"]
    print(f"Error {error['code']}: {error['message']}")
```

---

## JavaScript (fetch)

```javascript
const params = new URLSearchParams({ platform: "github", username: "torvalds" });

fetch(`http://localhost:5000/api/v1/extract?${params}`)
  .then(res => res.json())
  .then(data => {
    if (data.success) {
      console.log(data.data.name);       // Linus Torvalds
      console.log(data.data.followers);  // 314k
    } else {
      console.error(data.error.code, data.error.message);
    }
  });
```

---

## RapidAPI

After subscribing on RapidAPI, use the proxy host and key header provided in your dashboard.

### curl (RapidAPI)

```bash
curl "https://social-profile-extractor.p.rapidapi.com/api/v1/extract?platform=github&username=torvalds" \
  --header "X-RapidAPI-Key: YOUR_RAPIDAPI_KEY" \
  --header "X-RapidAPI-Host: social-profile-extractor.p.rapidapi.com"
```

### Python (RapidAPI)

```python
import requests

url = "https://social-profile-extractor.p.rapidapi.com/api/v1/extract"
headers = {
    "X-RapidAPI-Key": "YOUR_RAPIDAPI_KEY",
    "X-RapidAPI-Host": "social-profile-extractor.p.rapidapi.com",
}
params = {"platform": "github", "username": "torvalds"}

response = requests.get(url, headers=headers, params=params)
print(response.json())
```

### JavaScript (RapidAPI)

```javascript
const url = "https://social-profile-extractor.p.rapidapi.com/api/v1/extract"
  + "?platform=github&username=torvalds";

fetch(url, {
  headers: {
    "X-RapidAPI-Key": "YOUR_RAPIDAPI_KEY",
    "X-RapidAPI-Host": "social-profile-extractor.p.rapidapi.com",
  },
})
  .then(res => res.json())
  .then(console.log);
```

---

## Error Handling Example (Python)

```python
import requests

def get_profile(platform: str, username: str) -> dict:
    response = requests.get(
        "http://localhost:5000/api/v1/extract",
        params={"platform": platform, "username": username},
    )
    body = response.json()

    if not body["success"]:
        code = body["error"]["code"]
        message = body["error"]["message"]

        if response.status_code == 404:
            raise ValueError(f"Profile not found: {username}")
        elif response.status_code == 400:
            raise ValueError(f"Bad request: {message}")
        elif response.status_code == 504:
            raise TimeoutError("Platform did not respond in time")
        else:
            raise RuntimeError(f"API error [{code}]: {message}")

    return body["data"]


# Usage
try:
    profile = get_profile("github", "torvalds")
    print(profile["name"])
except ValueError as e:
    print(e)
```
