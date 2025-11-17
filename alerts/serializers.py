from rest_framework import serializers
from .models import Alert


class AlertSerializer(serializers.ModelSerializer):
    device_name = serializers.CharField(source='device.name', read_only=True)
    sensor_name = serializers.CharField(source='sensor.name', read_only=True)

    class Meta:
        model = Alert
        fields = [
            'id',
            'device',        # id du device
            'device_name',   # nom du device
            'sensor',        # id du capteur (peut être null)
            'sensor_name',   # nom du capteur (ou null)
            'level',
            'category',
            'message',
            'created_at',
            'is_sent',
            'is_acknowledged',
        ]
