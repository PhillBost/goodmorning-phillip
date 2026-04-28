from django.urls import path
from .views import test, weather

urlpatterns = [
    path('test/', test),
    path('weather/<str:city>', weather)
]