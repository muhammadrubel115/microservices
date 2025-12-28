from django.urls import path
from .views import dashboard
from django.urls import path
from .views import logout_view
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path("logout/", logout_view, name="logout"),
    path('home/', views.home, name='home'),
    path('notification/', views.notification, name='notification'),
    path('profile/', views.profile, name='profile'),
]