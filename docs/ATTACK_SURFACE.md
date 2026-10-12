# External Attack Surface

## Overview

Mini MetalDB is a Django web application with public pages, API endpoints,
authentication endpoints, and administrator functionality.

The external attack surface includes every endpoint that can be reached by a
browser or HTTP client.

---

## Public endpoints

| Method | Endpoint | Purpose | Authentication |
|---|---|---|---|
| GET | `/` | Homepage | No |
| GET | `/api/bands/` | Browse, search, filter and sort bands | No |
| GET | `/api/bands/browse/` | Return band list as JSON | No |
| GET | `/api/bands/<band_id>/` | Return band details as JSON | No |
| GET | `/api/bands/<band_id>/detail/` | Display band details page | No |
| POST | `/api/login/` | Authenticate a user | No |
| GET/POST | `/api/logout/` | Log out the current user | No |
| POST | `/api/bands/<band_id>/reviews/submit/` | Submit a review using JSON | Currently no |
| POST | `/api/bands/<band_id>/reviews/submit-form/` | Submit a review using HTML form | Currently no |

### Public endpoint risks

- Invalid or malicious input
- Injection attempts
- Spam and automated review submission
- Brute-force login attempts
- Access to archived or unintended records
- Cross-site request forgery
- Information disclosure through error messages

---

## Authenticated and administrator endpoints

| Method | Endpoint | Purpose | Required role |
|---|---|---|---|
| GET | `/api/admin-only/` | Verify administrator access | Admin |
| GET | `/api/bands/admin/` | Manage bands | Admin |
| GET/POST | `/api/bands/create-form/` | Create a band using HTML | Admin |
| POST | `/api/bands/create/` | Create a band using JSON | Admin |
| GET/POST | `/api/bands/edit/<band_id>/` | Edit a band | Admin |
| POST | `/api/bands/archive/<band_id>/` | Archive a band | Admin |
| POST | `/api/bands/delete/<band_id>/` | Delete a band | Admin |
| POST | `/api/genres/create/` | Create a genre | Admin should be required |
| POST | `/api/genres/edit/<genre_id>/` | Edit a genre | Admin should be required |
| POST | `/api/genres/delete/<genre_id>/` | Delete a genre | Admin should be required |
| POST | `/api/persons/create/` | Create a person | Admin should be required |
| POST | `/api/persons/delete/<person_id>/` | Delete a person | Admin should be required |
| GET | `/api/persons/admin/` | Manage people | Admin should be required |
| POST | `/api/bands/add-person/` | Link a person to a band | Admin should be required |
| POST | `/api/bands/remove-person/<link_id>/` | Remove a band/person link | Admin should be required |
| GET/POST | `/api/bands/cast-crew/admin/` | Manage band members and roles | Admin should be required |
| GET | `/admin/` | Django administration site | Staff/superuser |

Endpoints marked **“Admin should be required”** must be checked and protected
before production deployment.

---

## Security headers

Django currently provides or supports the following security headers through
middleware and settings:

| Header | Purpose |
|---|---|
| `X-Content-Type-Options: nosniff` | Prevents MIME-type sniffing |
| `X-Frame-Options: DENY` | Helps prevent clickjacking |
| `Referrer-Policy` | Limits referrer information |
| `Cross-Origin-Opener-Policy` | Separates the browsing context |
| `Strict-Transport-Security` | Forces HTTPS after production HTTPS is enabled |
| `Content-Security-Policy` | Restricts where scripts, styles and other resources can load from |

The project uses Django's `SecurityMiddleware` and
`XFrameOptionsMiddleware`.

Production settings should include:

```python
DEBUG = False

SECURE_SSL_REDIRECT = True

SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True

SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"

SECURE_REFERRER_POLICY = "same-origin"