from django.shortcuts import render
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from dotenv import load_dotenv
import os
import requests

from .models import WeatherReport

# PUT THIS IN A .ENV SOON :)
API_KEY_WEATHER = os.getenv("WEATHER_API_KEY")
# Create your views here.

@api_view(['GET'])
def test(request):
    return Response({"msg": "working"})

@api_view(['GET'])
def weather(request, city):
    if not city:
        return Response({"error": "City is required"}, status=status.HTTP_400_BAD_REQUEST)
    
    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY_WEATHER}&units=imperial"
    
    try:
        resp = requests.get(url, timeout=5)
        data = resp.json()

        if resp.status_code == 200:
            weather_data = {
                'city': f"{data['name']}, {data['sys']['country']}",
                'temperature': data['main']['temp'],
                'description': data['weather'][0]['description'].title(),
            }
            return Response(weather_data)
        return Response(
            {"error": data.get("message", "Could not fetch weather")},
            status=resp.status_code
        )
    except requests.RequestException:
        return Response(
            {"error": "Network error"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
    
@api_view(['GET'])
def gmail_auth(request):
    try:
        flow = Flow.from_client_secrets_file(
            CLIENT_SECRETS_FILE,
            scopes=["https://www.googleapis.com/auth/gmail.readonly"],
            redirect_uri="http://localhost:8000/api/auth/callback/"
        )

        auth_url, _ = flow.authorization_url(prompt='consent')

        return Response({"auth_url": auth_url}, status=status.HTTP_200_OK)

    except Exception as e:
        return Response(
            {"error": str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )