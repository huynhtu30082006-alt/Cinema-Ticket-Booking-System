# API contract — Auth / Movie / Showtime (Member 3)

All responses are JSON. Errors: `{"error": "..."}` with 400/404; unauthenticated `me` returns 401.

## Accounts
| Method | URL | Description |
|---|---|---|
| GET/POST | `/accounts/login/` | HTML login form (demo users: `user_a`, `user_b`, password `Demo@12345`) |
| POST | `/accounts/logout/` | Logout (POST + CSRF only) |
| GET/POST | `/accounts/register/` | Sign-up (password hashed + validated by Django) |
| GET | `/accounts/api/me/` | `{"authenticated": true, "id": 1, "username": "user_a"}` or 401 |

### Logging in from a Python script (for concurrency tests)
```python
import re, requests
BASE = "http://127.0.0.1:8000"
s = requests.Session()
token = re.search(r'csrfmiddlewaretoken" value="(.+?)"', s.get(f"{BASE}/accounts/login/").text).group(1)
s.post(f"{BASE}/accounts/login/", data={"username": "user_a", "password": "Demo@12345",
                                         "csrfmiddlewaretoken": token})
print(s.get(f"{BASE}/accounts/api/me/").json())
# For later POSTs (e.g. booking) send header X-CSRFToken: s.cookies["csrftoken"]
```

## Movies
| Method | URL | Response |
|---|---|---|
| GET | `/movies/api/` | `{"movies": [{"id","title","description","duration"}]}` |
| GET | `/movies/api/<id>/` | movie fields + `"showtimes": [{"id","start_time","room"}]` (upcoming only) |

## Showtimes
| Method | URL | Response |
|---|---|---|
| GET | `/showtimes/api/?movie=<id>` | `{"showtimes": [{"id","movie_id","movie","room","start_time"}]}` (upcoming only; `movie` optional) |
| GET | `/showtimes/api/<id>/` | one showtime |
| GET | `/showtimes/api/<id>/seats/` | showtime + `"seats": [{"showseat_id","seat_number","seat_type","status","price"}]` |

`showseat_id` is the id the Booking API (Member 4) should receive. `status` is `AVAILABLE` or `BOOKED`.

## HTML pages
`/`, `/movies/`, `/movies/<id>/`, `/showtimes/`, `/showtimes/<id>/` (seat map). Templates live in `templates/{accounts,movies,showtimes}/` — Frontend (Member 5) can restyle them freely.
