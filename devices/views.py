from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status, viewsets, permissions

from .models import Device, SensorType, Sensor
from alerts.models import Alert
from alerts.utils import send_alert_email
from rest_framework import generics
from .serializers import DeviceSerializer, SensorSerializer


def evaluate_alert(sensor, value: float):
    """
    Détermine le niveau et la catégorie d’alerte en fonction du type de capteur et de la valeur.
    Règles simples que tu pourras affiner.
    """
    level = "info"
    category = "other"
    message = f"{sensor.name} = {value}"

    st = (sensor.sensor_type.name or "").lower() if sensor.sensor_type else ""
    name_lower = sensor.name.lower()

    # 1) Intrusion / Mouvement (PIR)
    if "pir" in st or "mouvement" in name_lower or "motion" in name_lower:
        category = "intrusion"
        if value >= 1:
            level = "warning"
            message = f"Détection de mouvement sur {sensor.name}"

    # 2) Gaz (MQ-2, MQ-7, etc.)
    elif "mq" in st or "gaz" in name_lower or "gas" in name_lower:
        category = "gas"
        if sensor.threshold is not None and value > sensor.threshold:
            level = "critical"
            message = (
                f"Seuil de gaz dépassé sur {sensor.name} : "
                f"{value} > {sensor.threshold}"
            )
        elif value > 0:
            level = "warning"
            message = f"Présence de gaz détectée sur {sensor.name} ({value})"

    # 3) Fumée / Incendie (smoke, flame…) ou température élevée
    elif "smoke" in st or "fum" in name_lower or "flame" in st:
        category = "fire"
        if sensor.threshold is not None and value > sensor.threshold:
            level = "critical"
            message = f"Fumée / feu détecté sur {sensor.name} (valeur {value})"
        else:
            level = "warning"
            message = f"Suspicion de fumée sur {sensor.name} (valeur {value})"

    elif "temp" in st or "temperature" in st or "température" in name_lower:
        category = "fire"
        if sensor.threshold is not None and value > sensor.threshold:
            level = "major"
            message = (
                f"Température élevée sur {sensor.name} : "
                f"{value}° > {sensor.threshold}°"
            )

    # 4) Inondation / Eau
    elif "water" in st or "eau" in name_lower or "rain" in st or "rain" in name_lower:
        category = "flood"
        if sensor.threshold is not None and value > sensor.threshold:
            level = "major"
            message = f"Risque d'inondation détecté sur {sensor.name} ({value})"
        elif value > 0:
            level = "warning"
            message = f"Présence d'eau détectée sur {sensor.name} ({value})"

    # 5) Santé / Présence (ex : fréquence cardiaque, présence personne…)
    elif "heart" in st or "cardio" in st or "presence" in st or "présence" in name_lower:
        category = "health"
        level = "warning"
        message = f"Événement détecté sur capteur santé {sensor.name} ({value})"

    # 6) Système (batterie, alim…)
    elif "battery" in st or "batt" in name_lower or "system" in st:
        category = "system"
        if sensor.threshold is not None and value < sensor.threshold:
            level = "warning"
            message = f"Batterie faible sur {sensor.name} : {value} < {sensor.threshold}"

    # Si pas de règle spéciale mais seuil dépassé → major
    if level == "info" and sensor.threshold is not None and value > sensor.threshold:
        level = "major"
        message = f"Seuil dépassé sur {sensor.name} : {value} > {sensor.threshold}"

    return level, category, message


class DeviceListAPIView(generics.ListAPIView):
    queryset = Device.objects.all()
    serializer_class = DeviceSerializer
    
class DeviceListCreateAPIView(generics.ListCreateAPIView):
    queryset = Device.objects.all()
    serializer_class = DeviceSerializer


class DeviceRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Device.objects.all()
    serializer_class = DeviceSerializer


class SensorListCreateAPIView(generics.ListCreateAPIView):
    queryset = Sensor.objects.all()
    serializer_class = SensorSerializer


class SensorRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Sensor.objects.all()
    serializer_class = SensorSerializer


@api_view(['POST'])
@permission_classes([AllowAny])  # tu pourras mettre une vraie auth plus tard
def ingest_data(request):
    """
    Réception de données JSON depuis l'ESP32.

    Exemple JSON attendu :

    {
      "esp32_key": "abc123",
      "measurements": [
        {"sensor_name": "PIR Entrée", "type": "PIR", "value": 1},
        {"sensor_name": "Fumee Cuisine", "type": "MQ-2", "value": 350}
      ]
    }
    """
    esp32_key = request.data.get("esp32_key")
    measurements = request.data.get("measurements", [])

    if not esp32_key or not measurements:
        return Response(
            {"detail": "esp32_key ou measurements manquants"},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        device = Device.objects.get(esp32_key=esp32_key, is_active=True)
    except Device.DoesNotExist:
        return Response({"detail": "Device inconnu"}, status=status.HTTP_403_FORBIDDEN)

    device.last_seen = timezone.now()
    device.save(update_fields=['last_seen'])

    created_alerts = []

    for m in measurements:
        sensor_name = m.get("sensor_name")
        sensor_type_name = m.get("type")
        value = m.get("value")

        if sensor_name is None or sensor_type_name is None or value is None:
            continue

        sensor_type, _ = SensorType.objects.get_or_create(name=sensor_type_name)

        sensor, _ = Sensor.objects.get_or_create(
            device=device,
            name=sensor_name,
            defaults={"sensor_type": sensor_type}
        )

        sensor.sensor_type = sensor_type
        sensor.last_value = float(value)
        sensor.last_triggered = timezone.now()
        sensor.save()

        valeur_float = float(value)
        level, category, message = evaluate_alert(sensor, valeur_float)

        # On crée une alerte seulement si ce n'est pas "info"
        if level != "info":
            alert = Alert.objects.create(
                device=device,
                sensor=sensor,
                level=level,
                category=category,
                message=message,
            )
            created_alerts.append(alert)

            # 💌 Envoi email immédiat
            send_alert_email(alert)

    return Response(
        {"detail": "Données reçues", "alerts_created": len(created_alerts)},
        status=status.HTTP_201_CREATED
    )

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def me(request):
    """
    Retourne les infos de l'utilisateur connecté (via JWT).
    """
    user = request.user
    return Response({
        "id": user.id,
        "username": user.username,
        "email": user.email,
    })


class DeviceViewSet(viewsets.ModelViewSet):
    queryset = Device.objects.all().order_by('id')
    serializer_class = DeviceSerializer
    permission_classes = [permissions.IsAuthenticated]  # pour le dashboard
    
    def get_queryset(self):
        # L’utilisateur ne voit QUE ses devices
        return Device.objects.filter(owner=self.request.user)

    

    