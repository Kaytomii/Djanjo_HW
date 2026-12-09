import json
import time
from datetime import datetime, timezone

from django.http import HttpResponse
from django.shortcuts import redirect


class VisitMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        try:
            visit_count = max(0, int(request.COOKIES.get("visit_count", "0")))
        except (TypeError, ValueError):
            visit_count = 0

        response = self.get_response(request)
        response.set_cookie(
            "visit_count",
            str(visit_count + 1),
            max_age=30 * 24 * 60 * 60,
            httponly=True,
            samesite="Lax",
        )
        response.set_cookie(
            "last_visit",
            datetime.now(timezone.utc).isoformat(),
            max_age=30 * 24 * 60 * 60,
            httponly=True,
            samesite="Lax",
        )
        return response


class RequestLimitMiddleware:
    limit = 10
    window_seconds = 60

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path.startswith(("/static/", "/media/")):
            return self.get_response(request)

        now = time.time()
        try:
            timestamps = json.loads(request.COOKIES.get("request_timestamps", "[]"))
            if not isinstance(timestamps, list):
                timestamps = []
            timestamps = [
                float(timestamp)
                for timestamp in timestamps
                if now - float(timestamp) < self.window_seconds
            ]
        except (TypeError, ValueError, json.JSONDecodeError):
            timestamps = []

        if len(timestamps) >= self.limit:
            response = HttpResponse(
                "Request limit exceeded. Please try again in one minute.",
                status=429,
            )
        else:
            timestamps.append(now)
            response = self.get_response(request)

        response.set_cookie(
            "request_timestamps",
            json.dumps(timestamps),
            max_age=self.window_seconds,
            httponly=True,
            samesite="Lax",
        )
        return response


class RulesAccessMiddleware:
    exempt_paths = ("/rules/", "/static/", "/media/", "/favicon.ico", "/api/")

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if (
            not request.path.startswith(self.exempt_paths)
            and request.COOKIES.get("accepted_rules") != "1"
        ):
            return redirect("rules")
        return self.get_response(request)
