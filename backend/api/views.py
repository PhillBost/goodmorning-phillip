from django.shortcuts import render
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from dotenv import load_dotenv
import os
import requests

from .models import WeatherReport

load_dotenv()

# PUT THIS IN A .ENV SOON :)
API_KEY_WEATHER = os.getenv("WEATHER_API_KEY")
CLIENT_SECRETS_FILE = os.getenv("567177951433-t1g7ltiqbvp5ijpcbu9qqdb12d5gr1m4.apps.googleusercontent.com")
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
    
@api_view(['GET'])
def gmail_callback(request):
    try:
        flow = Flow.from_client_secrets_file(
            CLIENT_SECRETS_FILE,
            scopes=["http://www.googleapis.com/auth/gmail.readonly"],
            redirect_uri="http://localhost:8000/api/auth/callback/" 
        )

        return Response({"message": "Authenticated"}, status=status.HTTP_200_OK)
    except Exception as e:
        return Response(
            {"error": str(e)},
            status=status.HTTP_400_BAD_REQUEST
        )
    
@api_view(['GET'])
def get_emails(request):
    creds = request.session.get('credentials')

    if not creds:
        return Response(
            {"error": "Not authenticated"},
            status = status.HTTP_401_UNAUTHORIZED
        )
    try:
        credentials = Credentials(**creds)
        service = build('gmail', 'v1', credentials=credentials)

        results = service.users().messages().list(
            userId='me',
            maxResults=10
        ).execute()

        messages = results.get('messages', [])

        return Response(messages, status=status.HTTP_200_OK)
    except Exception as e:
        return Response(
            {"error": str(e)},
            status = status.HTTP_500_INTERNAL_SERVER_ERROR
        )