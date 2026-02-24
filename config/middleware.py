# config/middleware.py — yangi fayl
from django.shortcuts import redirect
from django.conf import settings

OCHIQ_URLLAR = ['/login/', '/admin/']

class LoginMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Login sahifasi va admin ochiq
        for url in OCHIQ_URLLAR:
            if request.path.startswith(url):
                return self.get_response(request)

        # Kirish tekshiruvi
        if not request.user.is_authenticated:
            return redirect(settings.LOGIN_URL)

        return self.get_response(request)