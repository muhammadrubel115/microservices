import requests
from django.conf import settings

def get_user(token):
    r = requests.get(
        f"{settings.BRAINLESS_BASE_URL}/auth/me/",
        headers={"Authorization": f"Bearer {token}"},
        timeout=5
    )
    if r.status_code != 200:
        return None
    return r.json()
