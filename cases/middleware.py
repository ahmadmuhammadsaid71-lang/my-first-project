from .audit import set_current_user, reset_current_user


class CurrentUserMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = getattr(request, 'user', None)
        token = set_current_user(user)
        try:
            return self.get_response(request)
        finally:
            reset_current_user(token)
