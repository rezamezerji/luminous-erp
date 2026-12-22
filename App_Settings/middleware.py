# proj/middleware.py
from django.shortcuts import render


class Custom404Middleware:
    """
    Catch any response with status 404 and replace it with our styled 404.html.
    Works even when DEBUG = True, because Django's technical_404_response()
    already ran and produced a 404 response before this middleware sees it.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        if response.status_code == 404:
            # Optional: don't override Django's own debug view for /404/ preview
            return render(request, "404.html", status=404)

        return response
