from django.urls import path
from .views import (
    login_view,
    dashboard_view,
    devices_view,
    alerts_view,
    stats_view,
)

urlpatterns = [
    path('login/', login_view, name='login'),
    path('dashboard/', dashboard_view, name='dashboard'),
    path('devices/', devices_view, name='devices'),
    path('alerts/', alerts_view, name='alerts'),
    path('stats/', stats_view, name='stats'),
]
