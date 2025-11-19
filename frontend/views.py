# frontend/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from devices.models import Device
from .models import Profile

User = get_user_model()


def register(request):
    """
    Page d'inscription appelée après la configuration WiFi du device.
    URL appelée par l'ESP32 : /register/?esp32_key=...
    """
    esp32_key = request.GET.get("esp32_key")

    if request.method == "POST":
        first_name = request.POST.get("first_name")
        last_name = request.POST.get("last_name")
        email = request.POST.get("email")
        password = request.POST.get("password")
        address = request.POST.get("address")
        birthdate = request.POST.get("birthdate")

        # on utilise l'email comme username
        username = email

        # 1) Création de l'utilisateur
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
        )

        # 2) Création / mise à jour du profil
        Profile.objects.update_or_create(
            user=user,
            defaults={
                "address": address,
                "birthdate": birthdate or None,
            }
        )

        # 3) Lier le device à ce user si esp32_key est fourni
        if esp32_key:
            Device.objects.update_or_create(
                esp32_key=esp32_key,
                defaults={
                    "name": "Device principal",
                    "location": address,
                    "owner": user,
                    "is_active": True,
                }
            )

        # 4) Connexion automatique de l'utilisateur
        login(request, user)

        return redirect("dashboard")

    return render(request, "frontend/register.html", {"esp32_key": esp32_key})


@login_required
def dashboard(request):
    """
    Dashboard : la page principale (le template dashboard.html que tu as déjà).
    Les données (devices, alertes, stats) sont récupérées en JS via /api/devices/ et /api/alerts/
    mais on limite ces endpoints côté DRF (voir plus bas).
    """
    return render(request, "frontend/dashboard.html")


@login_required
def profile_view(request):
    """
    Consultation / modification du profil utilisateur :
    - prénom, nom, email
    - adresse, date de naissance
    """
    user = request.user
    profile, _ = Profile.objects.get_or_create(user=user)

    if request.method == "POST":
        user.first_name = request.POST.get("first_name")
        user.last_name = request.POST.get("last_name")
        user.email = request.POST.get("email")
        user.username = user.email  # on garde l'email comme username

        profile.address = request.POST.get("address")
        birthdate = request.POST.get("birthdate")
        profile.birthdate = birthdate or None

        user.save()
        profile.save()

        return redirect("profile")

    return render(request, "frontend/profile.html", {
        "user": user,
        "profile": profile,
    })


@login_required
def add_device(request):
    """
    Formulaire pour ajouter un nouveau Device à son compte (si le client achète
    un deuxième ESP32).
    L'ESP32 devra être flashé avec le même esp32_key.
    """
    if request.method == "POST":
        name = request.POST.get("name")
        location = request.POST.get("location")
        esp32_key = request.POST.get("esp32_key")

        Device.objects.update_or_create(
            esp32_key=esp32_key,
            defaults={
                "name": name,
                "location": location,
                "owner": request.user,
                "is_active": True,
            }
        )

        return redirect("dashboard")

    return render(request, "frontend/add_device.html")

def register(request):

    if request.method == "POST":
        first_name = request.POST.get("first_name")
        last_name = request.POST.get("last_name")
        email = request.POST.get("email")
        username = email  # on utilise l’email comme username
        password = request.POST.get("password")
        address = request.POST.get("address")
        birthdate = request.POST.get("birthdate")

        # 1) Création de l’utilisateur
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name
        )

        # 2) On crée le Device pour cet utilisateur
        esp32_key = request.GET.get("esp32_key")  # transmis par l’ESP32
        if esp32_key:
            Device.objects.update_or_create(
                esp32_key=esp32_key,
                defaults={
                    "name": "Device installé",
                    "location": address,
                    "owner": user,
                }
            )

        # 3) Auto-login
        login(request, user)

        return redirect("dashboard")  # la vue dashboard de ton frontend

    return render(request, "frontend/register.html")


def login_view(request):
    return render(request, 'frontend/login.html')

def dashboard_view(request):
    return render(request, 'frontend/dashboard.html')

def devices_view(request):
    return render(request, 'frontend/devices.html')

def alerts_view(request):
    return render(request, 'frontend/alerts.html')

def stats_view(request):
    return render(request, 'frontend/stats.html')
