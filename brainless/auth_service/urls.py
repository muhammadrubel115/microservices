from django.urls import path
from .views import RegisterView, LoginView, ExchangeView, MeView
from django.urls import path
from auth_service.views import LogoutView

urlpatterns = [
    path("login/", LoginView, name="login"),
    path("register/", RegisterView, name="register"),
    
    
    path("exchange/", ExchangeView.as_view()),
    path("me/", MeView.as_view()),

    path("logout/", LogoutView.as_view(), name="logout"),
]
