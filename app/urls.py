# Author: Ala Rmida
from django.urls import path, include
from . import views


urlpatterns = [
 
    path("get_device_status/", views.get_device_status),
    path("get_filter_status/", views.get_filter_status),
    path("init_device/", views.init_device_parameters),

]