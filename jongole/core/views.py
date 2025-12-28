# jongole/core/views.py
import requests
from django.shortcuts import redirect, render
from django.conf import settings

import requests
from django.conf import settings
from django.shortcuts import render, redirect
from django.http import HttpResponseForbidden

from django.shortcuts import render, redirect
from django.conf import settings
import requests
from functools import wraps

# Custom decorator to require login by checking brainless JWT stored in session
from functools import wraps
from django.shortcuts import redirect
from django.http import HttpResponseForbidden
import requests

def jwt_login_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        access_token = request.session.get('access')
        code = request.GET.get('code')

        # Step 1: No token and no code → redirect to login
        if not access_token and not code:
            login_url = f"{settings.BRAINLESS_BASE_URL}/auth/login/?next={request.build_absolute_uri()}"
            return redirect(login_url)

        # Step 2: Exchange code for tokens if code exists but no token yet
        if code and not access_token:
            r = requests.post(
                f"{settings.BRAINLESS_BASE_URL}/auth/exchange/",
                json={"code": code},
                timeout=5,
            )
            if r.status_code != 200:
                # Exchange failed, redirect to login again
                return redirect(f"{settings.BRAINLESS_BASE_URL}/auth/login/?next={request.build_absolute_uri()}")

            data = r.json()
            request.session['access'] = data['access']
            request.session['refresh'] = data['refresh']

            # Redirect to same URL without 'code' param to avoid reuse issues
            clean_url = request.build_absolute_uri().split('?')[0]
            return redirect(clean_url)

        # Step 3: Fetch user info if not already in session
        if 'user' not in request.session:
            r = requests.get(
                f"{settings.BRAINLESS_BASE_URL}/auth/me/",
                headers={"Authorization": f"Bearer {request.session['access']}"},
                timeout=5,
            )
            if r.status_code != 200:
                request.session.flush()
                return redirect(f"{settings.BRAINLESS_BASE_URL}/auth/login/?next={request.build_absolute_uri()}")

            request.session['user'] = r.json()

        # Attach user info to request for use inside view
        request.user_info = request.session['user']

        # Proceed to the wrapped view
        return view_func(request, *args, **kwargs)

    return wrapper


@jwt_login_required
def dashboard(request):
    user = getattr(request, 'user_info', {})
    return render(request, "dashboard.html", {"user": user})




# jongole/core/views.py
import requests
from django.shortcuts import redirect
from django.conf import settings

def logout_view(request):
    refresh = request.session.get("refresh")
    access = request.session.get("access")

    # Clear local session first
    request.session.flush()

    # Revoke token in brainless
    if refresh:
        try:
            requests.post(
                f"{settings.BRAINLESS_BASE_URL}/auth/logout/",
                json={"refresh": refresh},
                headers={"Authorization": f"Bearer {access}"},
                timeout=5,
            )
        except requests.RequestException:
            pass

    # Redirect to login
    return redirect(
        f"{settings.BRAINLESS_BASE_URL}/auth/login/"
    )
@jwt_login_required
def home(request):
    user = request.session.get('user', {})
    return render(request, 'home.html', {'user': user})

@jwt_login_required
def notification(request):
    user = request.session.get('user', {})
    return render(request, 'notification.html', {'user': user})

@jwt_login_required
def profile(request):
    user = request.session.get('user', {})
    return render(request, 'profile.html', {'user': user})