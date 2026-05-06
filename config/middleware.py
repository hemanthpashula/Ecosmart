import os


class SecurityHeadersMiddleware:
    """
    Adds production-grade headers in a safe, env-configured way.
    Keeps defaults permissive enough for dev and CDN assets.
    """

    def __init__(self, get_response):
        self.get_response = get_response
        self.csp = os.getenv(
            "DJANGO_CSP",
            "default-src 'self' https:; "
            "script-src 'self' https: 'unsafe-inline'; "
            "style-src 'self' https: 'unsafe-inline'; "
            "img-src 'self' data: https:; "
            "connect-src 'self' https: ws: wss:; "
            "font-src 'self' https: data:; "
            "frame-ancestors 'none';",
        )

    def __call__(self, request):
        response = self.get_response(request)

        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault("Permissions-Policy", "geolocation=(), microphone=(), camera=()")
        response.headers.setdefault("Cross-Origin-Opener-Policy", "same-origin")
        response.headers.setdefault("Cross-Origin-Resource-Policy", "same-site")

        # CSP is optional; enable by setting DJANGO_CSP (uses a sensible default above).
        if self.csp:
            response.headers.setdefault("Content-Security-Policy", self.csp)

        return response

