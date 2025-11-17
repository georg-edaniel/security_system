from django.shortcuts import render, redirect

from django.shortcuts import render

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
