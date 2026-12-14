from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from django.views.decorators.http import require_GET

from showtimes.models import Showtime

from .models import Movie


def _upcoming_showtimes(movie):
    return (
        Showtime.objects.filter(movie=movie, start_time__gte=timezone.now())
        .select_related("room")
        .order_by("start_time")
    )


def _movie_dict(movie):
    return {
        "id": movie.id,
        "title": movie.title,
        "description": movie.description,
        "duration": movie.duration,
    }


def movie_list(request):
    return render(request, "movies/movie_list.html", {"movies": Movie.objects.order_by("title")})


def movie_detail(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    return render(
        request,
        "movies/movie_detail.html",
        {"movie": movie, "showtimes": _upcoming_showtimes(movie)},
    )


@require_GET
def api_movie_list(request):
    return JsonResponse({"movies": [_movie_dict(m) for m in Movie.objects.order_by("title")]})


@require_GET
def api_movie_detail(request, pk):
    try:
        movie = Movie.objects.get(pk=pk)
    except Movie.DoesNotExist:
        return JsonResponse({"error": "Movie not found"}, status=404)
    data = _movie_dict(movie)
    data["showtimes"] = [
        {
            "id": s.id,
            "start_time": s.start_time.isoformat(),
            "room": s.room.name,
        }
        for s in _upcoming_showtimes(movie)
    ]
    return JsonResponse(data)
