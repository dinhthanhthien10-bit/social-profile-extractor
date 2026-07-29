# API Reference

Base URL (local): `http://localhost:5000`  
Base URL (RapidAPI): provided in your RapidAPI dashboard after subscribing.

---

## GET /health

Check that the server is running.

**Parameters:** none

**Response `200`**

```json
{
  "status": "ok"
}
```

---

## GET /api/v1/platforms

List all platforms currently supported by the API.

**Parameters:** none

**Response `200`**

```json
{
  "success": true,
  "platforms": ["github"],
  "meta": {
    "response_time_ms": 1
  }
}
```

---

## GET /api/v1/extract

Extract a public profile from a supported platform.

### Query Parameters

| Parameter  | Type   | Required | Description |
|------------|--------|----------|-------------|
| `platform` | string | Yes | Platform name. Currently: `github` |
| `username` | string | Yes | The public username on that platform |

### Success Response `200`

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

### Data Fields

| Field | Type | Notes |
|-------|------|-------|
| `username` | string \| null | Login handle |
| `name` | string \| null | Display name |
| `bio` | string \| null | Profile bio. `null` if not set |
| `company` | string \| null | `null` if not set |
| `location` | string \| null | `null` if not set |
| `avatar_url` | string \| null | Full-size avatar image URL |
| `followers` | integer \| string \| null | Integer when exact, string (e.g. `"314k"`) when abbreviated by the platform |
| `following` | integer \| string \| null | Same as `followers` |
| `public_repos` | integer \| null | Count of public repositories |
| `profile_url` | string | Canonical URL of the profile page |

### Meta Fields

| Field | Type | Description |
|-------|------|-------------|
| `cached` | boolean | Always `false` in the current version |
| `response_time_ms` | integer | Server-side time in milliseconds to process the request |

---

## Error Responses

All errors return JSON — no HTML pages.

### Error Shape

```json
{
  "success": false,
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable description"
  }
}
```

### Error Codes

| HTTP Status | `code` | Trigger |
|-------------|--------|---------|
| `400` | `INVALID_REQUEST` | Missing or invalid `platform` / `username` parameter; unsupported platform |
| `404` | `PROFILE_NOT_FOUND` | Username does not exist on the platform |
| `429` | `RATE_LIMITED` | The upstream platform is rate-limiting this server |
| `504` | `UPSTREAM_TIMEOUT` | The upstream platform did not respond within 5 seconds |
| `500` | `INTERNAL_ERROR` | Unexpected server error |

### Error Examples

**400 — missing parameter**
```json
{
  "success": false,
  "error": {
    "code": "INVALID_REQUEST",
    "message": "'platform' query parameter is required"
  }
}
```

**400 — unsupported platform**
```json
{
  "success": false,
  "error": {
    "code": "INVALID_REQUEST",
    "message": "Unsupported platform 'twitter'. Supported: ['github']"
  }
}
```

**404 — profile not found**
```json
{
  "success": false,
  "error": {
    "code": "PROFILE_NOT_FOUND",
    "message": "Profile 'nobody' not found on github"
  }
}
```

**504 — upstream timeout**
```json
{
  "success": false,
  "error": {
    "code": "UPSTREAM_TIMEOUT",
    "message": "GitHub did not respond in time for 'torvalds'"
  }
}
```
