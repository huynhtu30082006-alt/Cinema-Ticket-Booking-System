import json

from django.http import JsonResponse
from django.views.decorators.http import require_POST

from .services import BookingError, book_seat


def _error(code, message, status):
    return JsonResponse({"success": False, "error": code, "message": message}, status=status)


def _parse_showseat_id(request):
    raw = None
    if request.content_type == "application/json":
        try:
            body = json.loads(request.body or b"{}")
        except (ValueError, UnicodeDecodeError):
            return None
        if isinstance(body, dict):
            raw = body.get("showseat_id")
    else:
        raw = request.POST.get("showseat_id")
    if isinstance(raw, bool):
        return None
    try:
        value = int(raw)
    except (TypeError, ValueError):
        return None
    return value if value > 0 else None


@require_POST
def api_book_seat(request):
    if not request.user.is_authenticated:
        return _error("unauthenticated", "Login required.", 401)

    showseat_id = _parse_showseat_id(request)
    if showseat_id is None:
        return _error("invalid_showseat_id", "showseat_id must be a positive integer.", 400)

    try:
        booking = book_seat(request.user, showseat_id)
    except BookingError as exc:
        return _error(exc.code, exc.message, exc.status_code)

    return JsonResponse(
        {
            "success": True,
            "booking": {
                "id": booking.id,
                "showseat_id": booking.showseat_id,
                "status": booking.status,
                "booking_time": booking.booking_time.isoformat(),
            },
        },
        status=201,
    )