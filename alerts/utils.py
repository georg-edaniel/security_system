from django.conf import settings
from django.core.mail import send_mail

def send_alert_email(alert):
    """
    Envoie un email via Gmail pour une alerte donnée.
    """
    subject = f"[{alert.level.upper()}][{alert.category.upper()}] Alerte sur {alert.device.name}"
    message = (
        f"Device : {alert.device.name}\n"
        f"Catégorie : {alert.get_category_display()}\n"
        f"Capteur : {alert.sensor.name if alert.sensor else 'N/A'}\n"
        f"Niveau : {alert.get_level_display()} ({alert.level})\n"
        f"Message : {alert.message}\n"
        f"Date : {alert.created_at}\n"
        f"Localisation : {alert.device.location}\n"
    )

    recipient = settings.SECURITY_ALERT_RECIPIENT

    sent = send_mail(
        subject,
        message,
        settings.EMAIL_HOST_USER,
        [recipient],
        fail_silently=False,
    )

    if sent:
        alert.is_sent = True
        alert.save(update_fields=['is_sent'])
