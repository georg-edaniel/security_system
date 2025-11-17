from django.db import models
from django.utils import timezone
from devices.models import Device, Sensor

class Alert(models.Model):
    # NIVEAU DE GRAVITÉ
    LEVEL_CHOICES = (
        ('info', 'Information'),              # log simple
        ('warning', 'Avertissement'),         # à surveiller
        ('major', 'Alerte majeure'),          # sérieux
        ('critical', 'Critique / Urgence'),   # très grave
    )

    # TYPE / CATÉGORIE D’ALERTE
    CATEGORY_CHOICES = (
        ('intrusion', 'Intrusion / Mouvement'),
        ('fire', 'Incendie / Fumée / Température'),
        ('gas', 'Gaz / Fuite'),
        ('flood', 'Inondation / Eau'),
        ('health', 'Santé / Présence'),
        ('system', 'Système / Panne'),
        ('other', 'Autre'),
    )

    device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name='alerts')
    sensor = models.ForeignKey(
        Sensor,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='alerts'
    )

    level = models.CharField(max_length=10, choices=LEVEL_CHOICES, default='info')
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='other')

    message = models.TextField()
    created_at = models.DateTimeField(default=timezone.now)
    is_sent = models.BooleanField(default=False)
    is_acknowledged = models.BooleanField(default=False)

    def __str__(self):
        return f"[{self.level.upper()}][{self.category}] {self.device.name} - {self.created_at:%Y-%m-%d %H:%M}"
