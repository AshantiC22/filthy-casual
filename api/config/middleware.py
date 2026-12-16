"""Answers the load balancer's health check before Django validates the Host header."""
from shop.views import health


class HealthCheckMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path == "/api/health":
            return health(request)
        return self.get_response(request)
