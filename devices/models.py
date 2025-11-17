from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class Device(models.Model):
    """
    Représente un ESP32 physique installé sur site.
    """
    name = models.CharField(max_length=100)           # ex: ESP32 Salon
    esp32_key = models.CharField(max_length=64, unique=True)  # clé API envoyée dans les headers
    location = models.CharField(max_length=150, blank=True)   # ex: Maison, Bureau
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='devices')
    is_active = models.BooleanField(default=True)
    last_seen = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.name} ({self.location})"


class SensorType(models.Model):
    """
    Type de capteur : PIR, MQ-2, DHT22, etc.
    """
    name = models.CharField(max_length=50)           # ex: PIR, MQ-2, DHT22
    unit = models.CharField(max_length=20, blank=True)  # ex: °C, %, ppm, bool
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Sensor(models.Model):
    """
    Capteur physiquement relié à un Device (ESP32).
    """
    device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name='sensors')
    sensor_type = models.ForeignKey(SensorType, on_delete=models.SET_NULL, null=True)
    name = models.CharField(max_length=100)          # ex: PIR Entrée, Fumée Cuisine
    pin = models.CharField(max_length=10, blank=True)  # GPIO4, GPIO5...
    threshold = models.FloatField(null=True, blank=True)  # seuil d’alerte
    is_active = models.BooleanField(default=True)

    last_value = models.FloatField(null=True, blank=True)
    last_triggered = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.name} - {self.device.name}"
