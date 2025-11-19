# alerts/views.py
from rest_framework import generics, viewsets, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.utils import timezone

from devices.models import Device
from .models import Alert
from .serializers import AlertSerializer
from .utils import send_alert_email


@api_view(['POST'])
@permission_classes([AllowAny])  # on pourra sécuriser plus tard avec une clé API
def ingest_data(request):
    """
    Endpoint appelé par l'ESP32.

    JSON attendu :
    {
      "device_key": "esp32-salon-001",
      "measures": {...},
      "alerts": [
        {"category": "gas", "level": "major", "message": "..."},
        ...
      ]
    }
    """
    device_key = request.data.get("device_key")
    measures = request.data.get("measures", {})
    alerts_data = request.data.get("alerts", [])

    if not device_key:
        return Response(
            {"detail": "device_key manquant."},
            status=status.HTTP_400_BAD_REQUEST
        )

    # IMPORTANT : le champ dans Device s'appelle esp32_key
    try:
        device = Device.objects.get(esp32_key=device_key)
    except Device.DoesNotExist:
        return Response(
            {"detail": f"Device avec esp32_key='{device_key}' introuvable."},
            status=status.HTTP_404_NOT_FOUND
        )

    # Met à jour last_seen
    device.last_seen = timezone.now()
    device.save(update_fields=['last_seen'])

    created_alerts = []
    valid_categories = dict(Alert.CATEGORY_CHOICES).keys()

    for a in alerts_data:
        raw_cat = a.get("category", "other")
        level = a.get("level", "info")
        message = a.get("message", "")

        # Mapping des catégories pour coller à CATEGORY_CHOICES
        if raw_cat == "climate": #=
            category = "health"      # T°/humidité
        elif raw_cat == "presence":
            category = "health"      # présence / mouvement “doux”
        elif raw_cat == "panic":
            category = "system"      # événement critique
        elif raw_cat in valid_categories:
            category = raw_cat
        else:
            category = "other"

        alert = Alert.objects.create(
            device=device,
            sensor=None,         # pour l'instant on ne lie pas un Sensor précis
            category=category,
            level=level,
            message=message,
        )

        created_alerts.append(alert)

        # Email uniquement pour major/critical
        if level in ("major", "critical"):
            send_alert_email(alert)
            alert.is_sent = True
            alert.save(update_fields=['is_sent'])

    serialized = AlertSerializer(created_alerts, many=True)

    return Response(
        {
            "detail": "Données reçues.",
            "device": device_key,
            "alerts_created": serialized.data,
        },
        status=status.HTTP_201_CREATED
    )


class AlertListAPIView(generics.ListAPIView):
    queryset = Alert.objects.all().order_by('-created_at')
    serializer_class = AlertSerializer


class AlertRetrieveUpdateAPIView(generics.RetrieveUpdateAPIView):
    queryset = Alert.objects.all()
    serializer_class = AlertSerializer


class AlertViewSet(viewsets.ModelViewSet):
    queryset = Alert.objects.all().order_by('-created_at')
    serializer_class = AlertSerializer
    permission_classes = [permissions.IsAuthenticated]  # utilisé par le dashboard
    
    def get_queryset(self):
        # n’afficher que les alertes liées aux devices de cet utilisateur
        return Alert.objects.filter(device__owner=self.request.user).order_by('-created_at')
    



