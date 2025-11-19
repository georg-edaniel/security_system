# frontend/models.py
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    address = models.CharField(max_length=255, blank=True)
    birthdate = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"Profil de {self.user.username}"
