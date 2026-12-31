from django.urls import path
from .views import analyze_view, health_view
urlpatterns = [path("api/health/", health_view), path("api/analyze/", analyze_view)]
