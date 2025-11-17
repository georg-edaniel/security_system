from django.urls import path
from .views import AlertListAPIView, AlertRetrieveUpdateAPIView

urlpatterns = [
    path('alerts/', AlertListAPIView.as_view(), name='alerts-list'),
    path('alerts/<int:pk>/', AlertRetrieveUpdateAPIView.as_view(), name='alerts-detail'),
]
