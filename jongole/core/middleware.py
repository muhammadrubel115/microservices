from .brainless import get_user

class BrainlessAuthMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.user_service = None
        auth = request.headers.get("Authorization")

        if auth and auth.startswith("Bearer "):
            request.user_service = get_user(auth.split()[1])

        return self.get_response(request)
