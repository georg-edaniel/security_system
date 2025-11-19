from django.urls import path
from .views import (
    login_view,
    dashboard_view,
    devices_view,
    alerts_view,
    stats_view,
    register,
    profile_view,
    add_device,
)

urlpatterns = [
    path('login/', login_view, name='login'),
    path('dashboard/', dashboard_view, name='dashboard'),
    path('devices/', devices_view, name='devices'),
    path('alerts/', alerts_view, name='alerts'),
    path('stats/', stats_view, name='stats'),
    path('register/', register, name='register'),
    path('profile/', profile_view, name='profile'),
    path('devices/add/', add_device, name='add_device'),
]

