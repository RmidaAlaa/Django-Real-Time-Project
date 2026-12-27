# Author: Ala Rmida
from django.urls import re_path

from . import consumers

websocket_urlpatterns = [
    re_path(r'ws/command/', consumers.ScreenConsumer.as_asgi()),
    re_path(r'ws/sensor/', consumers.sensorCosumer.as_asgi()),
    re_path(r'ws/alarm/', consumers.alarmCosumer.as_asgi()),


]