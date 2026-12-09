import jwt
import requests
from django.conf import settings


def connection_token(user):
    user_id = str(user.id) if user.is_authenticated else ""
    return jwt.encode({"sub": user_id}, settings.CENTRIFUGO_TOKEN_SECRET, algorithm="HS256")


def publish(channel, data):
    response = requests.post(
        f"{settings.CENTRIFUGO_API_URL}/publish",
        json={"channel": channel, "data": data},
        headers={"X-API-Key": settings.CENTRIFUGO_API_KEY},
        timeout=5,
    )
    response.raise_for_status()