from django.urls import path
from .views import (
    ingest_data,
    DeviceListCreateAPIView,
    DeviceRetrieveUpdateDestroyAPIView,
    SensorListCreateAPIView,
    SensorRetrieveUpdateDestroyAPIView,
)
from .views import me  # ta vue me() ajoutée avant

urlpatterns = [
    path('ingest/', ingest_data, name='esp32-ingest'),

    # Auth utilisateur (profil)
    path('me/', me, name='api-me'),

    # CRUD Devices
    path('devices/', DeviceListCreateAPIView.as_view(), name='devices-list-create'),
    path('devices/<int:pk>/', DeviceRetrieveUpdateDestroyAPIView.as_view(), name='devices-detail'),

    # CRUD Sensors
    path('sensors/', SensorListCreateAPIView.as_view(), name='sensors-list-create'),
    path('sensors/<int:pk>/', SensorRetrieveUpdateDestroyAPIView.as_view(), name='sensors-detail'),
]
