from itertools import groupby

from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from django.views.decorators.http import require_GET

from .models import ShowSeat, Showtime


def _showtime_dict(s):
    return {
        "id": s.id,
        "movie_id": s.movie_id,
        "movie": s.movie.title,
        "room": s.room.name,
        "start_time": s.start_time.isoformat(),
    }


def _show_seats(showtime):
    return list(
        ShowSeat.objects.filter(showtime=showtime)
        .select_related("seat")
        .order_by("seat__seat_number")
    )


def _seat_dict(ss):
    return {
        "showseat_id": ss.id,
        "seat_number": ss.seat.seat_number,
        "seat_type": ss.seat.seat_type,
        "status": ss.status,
        "price": int(ss.price),
    }


def showtime_list(request):
    showtimes = (
        Showtime.objects.filter(start_time__gte=timezone.now())
        .select_related("movie", "room")
        .order_by("start_time")
    )
    return render(request, "showtimes/showtime_list.html", {"showtimes": showtimes})


def showtime_detail(request, pk):
    showtime = get_object_or_404(Showtime.objects.select_related("movie", "room"), pk=pk)
    seats = _show_seats(showtime)
    # Group into rows (A, B, C...) for the seat map
    rows = [
        (row, list(items))
        for row, items in groupby(seats, key=lambda ss: ss.seat.seat_number[0])
    ]
    available = sum(1 for ss in seats if ss.status == ShowSeat.Status.AVAILABLE)
    return render(
        request,
        "showtimes/showtime_detail.html",
        {"showtime": showtime, "rows": rows, "available": available, "total": len(seats)},
    )


@require_GET
def api_showtime_list(request):
    """GET /showtimes/api/?movie=<id> — upcoming showtimes, optionally for one movie."""
    qs = Showtime.objects.filter(start_time__gte=timezone.now()).select_related("movie", "room")
    movie_id = request.GET.get("movie")
    if movie_id:
        if not movie_id.isdigit():
            return JsonResponse({"error": "movie must be an integer id"}, status=400)
        qs = qs.filter(movie_id=int(movie_id))
    return JsonResponse({"showtimes": [_showtime_dict(s) for s in qs.order_by("start_time")]})


@require_GET
def api_showtime_detail(request, pk):
    try:
        showtime = Showtime.objects.select_related("movie", "room").get(pk=pk)
    except Showtime.DoesNotExist:
        return JsonResponse({"error": "Showtime not found"}, status=404)
    return JsonResponse(_showtime_dict(showtime))


@require_GET
def api_showtime_seats(request, pk):
    """GET /showtimes/api/<id>/seats/ — seat map with AVAILABLE/BOOKED status."""
    try:
        showtime = Showtime.objects.select_related("movie", "room").get(pk=pk)
    except Showtime.DoesNotExist:
        return JsonResponse({"error": "Showtime not found"}, status=404)
    data = _showtime_dict(showtime)
    data["seats"] = [_seat_dict(ss) for ss in _show_seats(showtime)]
    return JsonResponse(data)
