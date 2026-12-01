from django.urls import path

from src.presentation.api import api

urlpatterns = [
    path("api/", api.urls),
]
