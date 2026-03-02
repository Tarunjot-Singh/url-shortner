# URL Shortener API Documentation

## Base URL
```
http://localhost:8000/api/v1
```

---

## 1. URL Management Endpoints

### 1.1 Redirect to Original URL
Redirect to the original URL and record click analytics.

**Endpoint:** `GET /urls/redirect/{short_code}`

**Status Code:** `302 Found`

#### Path Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `short_code` | String | ✅ Yes | The short code to redirect from |

#### Success Response (302)
Redirects to the `original_url` with HTTP 302 status code.

**Example:**
```
GET /urls/redirect/abc123
Location: https://example.com/very/long/url/path
```

#### Error Responses

**404 Not Found**
```json
{
  "error": "NOT_FOUND",
  "message": "Short URL not found"
}
```

---

### 1.2 Create Short URL
Create a new shortened URL with optional custom code.

**Endpoint:** `POST /urls`

**Status Code:** `201 Created`

#### Request Body
```json
{
  "original_url": "https://example.com/very/long/url/path",
  "custom_code": "abc123",
  "title": "Example Site",
  "description": "A great example",
  "expires_at": "2026-04-02T16:30:00",
  "tags": ["important", "website"]
}
```

#### Request Fields

| Field | Type | Required | Constraints | Description |
|-------|------|----------|-------------|-------------|
| `original_url` | URL | ✅ Yes | Valid HTTP(S) URL | The URL to shorten |
| `custom_code` | String | ❌ No | 3-10 chars | Custom short code; auto-generated if omitted |
| `title` | String | ❌ No | Max 255 chars | Human-readable title |
| `description` | String | ❌ No | No length limit | Optional description |
| `expires_at` | DateTime | ❌ No | ISO 8601 format | Expiration date; defaults to 30 days from now |
| `tags` | Array | ❌ No | Array of strings | Optional tags for categorization |

#### Success Response (201)
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "short_code": "abc123",
  "original_url": "https://example.com/very/long/url/path",
  "short_url": "https://short.url/abc123",
  "title": "Example Site",
  "description": "A great example",
  "click_count": 0,
  "is_active": true,
  "created_at": "2026-03-02T16:30:00",
  "expires_at": "2026-04-02T16:30:00"
}
```

#### Error Responses

**409 Conflict** - Duplicate short code
```json
{
  "error": "CONFLICT",
  "message": "Short code 'abc123' already exists"
}
```

**422 Unprocessable Entity** - Invalid input
```json
{
  "detail": [
    {
      "type": "string_type",
      "loc": ["body", "original_url"],
      "msg": "Input should be a valid URL",
      "input": "not-a-url"
    }
  ]
}
```

---

### 1.3 Get URL Details
Retrieve details of a shortened URL.

**Endpoint:** `GET /urls/{short_code}`

**Status Code:** `200 OK`

#### Path Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `short_code` | String | ✅ Yes | The short code to retrieve |

#### Success Response (200)
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "short_code": "abc123",
  "original_url": "https://example.com/very/long/url/path",
  "title": "Example Site",
  "description": "A great example",
  "click_count": 42,
  "is_active": true,
  "created_at": "2026-03-02T16:30:00",
  "updated_at": "2026-03-02T17:45:00",
  "expires_at": "2026-04-02T16:30:00",
  "last_accessed": "2026-03-02T17:44:59"
}
```

#### Error Responses

**404 Not Found**
```json
{
  "error": "NOT_FOUND",
  "message": "Short URL not found"
}
```

---

### 1.4 List All URLs
Get paginated list of all shortened URLs.

**Endpoint:** `GET /urls`

**Status Code:** `200 OK`

#### Query Parameters

| Parameter | Type | Default | Max | Description |
|-----------|------|---------|-----|-------------|
| `skip` | Integer | 0 | - | Number of records to skip (offset) |
| `limit` | Integer | 100 | 1000 | Maximum records to return |

#### Example Request
```
GET /urls?skip=0&limit=10
GET /urls?skip=20&limit=10
```

#### Success Response (200)
```json
[
  {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "short_code": "abc123",
    "original_url": "https://example.com/path1",
    "title": "Example 1",
    "description": "First example",
    "click_count": 42,
    "is_active": true,
    "created_at": "2026-03-02T16:30:00",
    "expires_at": "2026-04-02T16:30:00"
  }
]
```

---

### 1.5 Delete URL
Delete a shortened URL.

**Endpoint:** `DELETE /urls/{short_code}`

**Status Code:** `204 No Content`

#### Path Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `short_code` | String | ✅ Yes | The short code to delete |

#### Success Response (204)
No response body

#### Error Responses

**404 Not Found**
```json
{
  "error": "NOT_FOUND",
  "message": "Short URL not found"
}
```

---

## 2. Analytics Endpoints

### 2.1 Get URL Analytics
Retrieve analytics for a specific shortened URL.

**Endpoint:** `GET /analytics/{short_code}`

**Status Code:** `200 OK`

#### Path Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `short_code` | String | ✅ Yes | The short code to get analytics for |

#### Response Fields

| Field | Type | Description |
|-------|------|-------------|
| `short_code` | String | The short code |
| `total_clicks` | Integer | Total number of clicks |
| `unique_visitors` | Integer | Number of unique visitors |
| `top_referrers` | Object | Referrers with click counts |
| `countries` | Object | Countries with click counts |
| `last_30_days_clicks` | Array | Daily click data for last 30 days |

#### Success Response (200)
```json
{
  "short_code": "abc123",
  "total_clicks": 42,
  "unique_visitors": 28,
  "top_referrers": {
    "google.com": 15,
    "twitter.com": 8,
    "direct": 19
  },
  "countries": {
    "US": 25,
    "UK": 10,
    "CA": 7
  },
  "last_30_days_clicks": [
    {
      "date": "2026-03-02",
      "clicks": 5
    },
    {
      "date": "2026-03-01",
      "clicks": 8
    }
  ]
}
```

#### Error Responses

**404 Not Found**
```json
{
  "error": "NOT_FOUND",
  "message": "Analytics not found"
}
```

---

### 2.2 Get System Analytics
Retrieve overall system-wide analytics.

**Endpoint:** `GET /analytics`

**Status Code:** `200 OK`

#### Response Fields

| Field | Type | Description |
|-------|------|-------------|
| `total_urls` | Integer | Total URLs created |
| `total_clicks` | Integer | Total clicks across all URLs |
| `active_urls` | Integer | Number of active (non-expired) URLs |
| `expired_urls` | Integer | Number of expired URLs |
| `unique_visitors` | Integer | Total unique visitors |
| `average_clicks_per_url` | Float | Average clicks per URL |
| `most_popular_url` | Object | Most clicked URL details |

#### Success Response (200)
```json
{
  "total_urls": 156,
  "total_clicks": 5420,
  "active_urls": 142,
  "expired_urls": 14,
  "unique_visitors": 2150,
  "average_clicks_per_url": 34.7,
  "most_popular_url": {
    "short_code": "popular",
    "clicks": 342
  }
}
```

---

## 3. Admin Endpoints

### 3.1 Cleanup Expired URLs
Delete all expired URLs from the database.

**Endpoint:** `POST /admin/cleanup`

**Status Code:** `200 OK`

#### Request Body
No body required

#### Response Fields

| Field | Type | Description |
|-------|------|-------------|
| `deleted_count` | Integer | Number of URLs deleted |

#### Success Response (200)
```json
{
  "deleted_count": 14
}
```

---

### 3.2 Get Admin Statistics
Retrieve comprehensive administrative statistics.

**Endpoint:** `GET /admin/stats`

**Status Code:** `200 OK`

#### Response Fields

| Field | Type | Description |
|-------|------|-------------|
| `total_urls_created` | Integer | Total URLs ever created |
| `total_urls_active` | Integer | Currently active URLs |
| `total_urls_expired` | Integer | Expired URLs |
| `total_clicks` | Integer | Total clicks across all URLs |
| `unique_systems` | Integer | Unique visitors |
| `top_5_urls` | Array | Top 5 most clicked URLs |
| `daily_statistics` | Array | Daily stats for last N days |

#### Success Response (200)
```json
{
  "total_urls_created": 156,
  "total_urls_active": 142,
  "total_urls_expired": 14,
  "total_clicks": 5420,
  "unique_systems": 2150,
  "top_5_urls": [
    {
      "short_code": "popular1",
      "clicks": 342,
      "created_at": "2026-01-15T10:00:00"
    }
  ],
  "daily_statistics": [
    {
      "date": "2026-03-02",
      "urls_created": 5,
      "clicks": 145
    }
  ]
}
```

---

## 4. Error Handling

### Standard Error Response Format
```json
{
  "error": "ERROR_CODE",
  "message": "Human-readable error message"
}
```

### HTTP Status Codes

| Status | Code | Description |
|--------|------|-------------|
| 200 | OK | Request successful |
| 201 | CREATED | Resource created successfully |
| 204 | NO CONTENT | Request successful, no content to return |
| 400 | BAD_REQUEST | Invalid request format |
| 404 | NOT_FOUND | Resource not found |
| 409 | CONFLICT | Resource conflict (e.g., duplicate short code) |
| 422 | UNPROCESSABLE_ENTITY | Validation error |
| 429 | TOO_MANY_REQUESTS | Rate limit exceeded |
| 500 | INTERNAL_ERROR | Server error |

---

## 5. Common Patterns

### DateTime Format
All datetime fields use ISO 8601 format:
```
2026-03-02T16:30:00
2026-03-02T16:30:00.123456
2026-03-02T16:30:00Z
```

### Pagination
Endpoints supporting pagination use:
- `skip`: Number of records to skip (0-based offset)
- `limit`: Maximum records to return (default 100, max 1000)

---

## 6. Examples

### Example 1: Redirect to Original URL
```bash
curl -L http://localhost:8000/api/v1/urls/redirect/github
# Follows the redirect and returns the content from the original URL
# Without -L flag, you'll see the 302 redirect response:
# HTTP/1.1 302 Found
# Location: https://github.com/user/repo
```

### Example 2: Create Custom Short URL
```bash
curl -X POST http://localhost:8000/api/v1/urls \
  -H "Content-Type: application/json" \
  -d '{
    "original_url": "https://github.com/user/repo",
    "custom_code": "github",
    "title": "My GitHub Profile",
    "tags": ["social", "development"]
  }'
```

### Example 3: Create Auto-Generated Short URL
```bash
curl -X POST http://localhost:8000/api/v1/urls \
  -H "Content-Type: application/json" \
  -d '{
    "original_url": "https://example.com/article/very-long-title"
  }'
```

### Example 4: Get URL Analytics
```bash
curl http://localhost:8000/api/v1/analytics/github
```

### Example 5: List URLs with Pagination
```bash
curl "http://localhost:8000/api/v1/urls?skip=0&limit=20"
```

### Example 6: Delete URL
```bash
curl -X DELETE http://localhost:8000/api/v1/urls/github
```

---

## 7. Rate Limiting

Rate limiting is enabled by default:
- **Limit:** 100 requests per 60 seconds per IP
- **Response:** 429 Too Many Requests when exceeded

---

## 8. Interactive Documentation

- **Swagger UI:** http://localhost:8000/api/docs
- **ReDoc:** http://localhost:8000/api/redoc
- **OpenAPI JSON:** http://localhost:8000/api/openapi.json
