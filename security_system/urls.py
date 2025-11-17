# security_system/urls.py
from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from devices.views import DeviceViewSet
from alerts.views import AlertViewSet, ingest_data

router = DefaultRouter()
router.register(r'devices', DeviceViewSet, basename='devices')
router.register(r'alerts', AlertViewSet, basename='alerts')

urlpatterns = [
    path('admin/', admin.site.urls),

    # Auth JWT
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # Ingest ESP32 (AllowAny ou clé API)
    path('api/ingest/', ingest_data, name='esp32-ingest'),

    # API REST devices + alerts
    path('api/', include(router.urls)),

    # Frontend
    path('', include('frontend.urls')),
]
