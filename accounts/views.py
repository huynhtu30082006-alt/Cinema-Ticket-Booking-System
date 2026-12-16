from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.views import LoginView, LogoutView
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_GET

from .forms import RegisterForm


class CinemaLoginView(LoginView):
    template_name = "accounts/login.html"
    redirect_authenticated_user = True


class CinemaLogoutView(LogoutView):
    """Django 5 requires POST for logout (CSRF-protected)."""


def register(request):
    if request.user.is_authenticated:
        return redirect("home")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Account created. You are now logged in.")
        return redirect("home")
    return render(request, "accounts/register.html", {"form": form})


@require_GET
def api_me(request):
    """Who am I? Useful for the frontend and for test scripts to verify a session."""
    if not request.user.is_authenticated:
        return JsonResponse({"authenticated": False}, status=401)
    return JsonResponse(
        {
            "authenticated": True,
            "id": request.user.id,
            "username": request.user.username,
        }
    )
