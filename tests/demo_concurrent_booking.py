"""Demo: nhiều request cùng đặt 1 ghế qua HTTP. Chạy khi runserver đang bật."""
import re
import sys
import threading

import requests

BASE = "http://127.0.0.1:8000"
USERS = ["user_a", "user_b"]
PASSWORD = "Demo@12345"
N = int(sys.argv[1]) if len(sys.argv) > 1 else 2   # số request đồng thời
SHOWTIME_ID = int(sys.argv[2]) if len(sys.argv) > 2 else 1


def login(username):
    s = requests.Session()
    page = s.get(f"{BASE}/accounts/login/")
    token = re.search(r'csrfmiddlewaretoken" value="(.+?)"', page.text).group(1)
    s.post(
        f"{BASE}/accounts/login/",
        data={"username": username, "password": PASSWORD, "csrfmiddlewaretoken": token},
    )
    assert s.get(f"{BASE}/accounts/api/me/").status_code == 200, "Login failed"
    return s


# Chọn ghế AVAILABLE đầu tiên của suất chiếu
seats = requests.get(f"{BASE}/showtimes/api/{SHOWTIME_ID}/seats/").json()["seats"]
target = next(s for s in seats if s["status"] == "AVAILABLE")
print(f"Target: ghế {target['seat_number']} (showseat_id={target['showseat_id']})")

sessions = [login(USERS[i % len(USERS)]) for i in range(N)]
barrier = threading.Barrier(N)
results = [None] * N


def worker(i):
    s = sessions[i]
    barrier.wait()  # tất cả bắn request cùng lúc
    r = s.post(
        f"{BASE}/bookings/api/book/",
        json={"showseat_id": target["showseat_id"]},
        headers={"X-CSRFToken": s.cookies.get("csrftoken", "")},
    )
    results[i] = (USERS[i % len(USERS)], r.status_code, r.json())


threads = [threading.Thread(target=worker, args=(i,)) for i in range(N)]
[t.start() for t in threads]
[t.join() for t in threads]

for i, (user, code, body) in enumerate(results, 1):
    print(f"Request {i} ({user}): HTTP {code} -> {body.get('error') or 'Booking Success'}")

ok = sum(1 for _, code, _ in results if code == 201)
print(f"\nThành công: {ok} | Bị từ chối: {N - ok}")