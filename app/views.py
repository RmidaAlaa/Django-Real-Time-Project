# Author: Ala Rmida
from django.http import JsonResponse
from .models import Device, AirFilter, UvFilter, ParticuleFilter
from .serializers import AirFilterSerializer, ParticuleFilterSerializer, UvFilterSerializer
from .agents.configureDevice import initDevice
from django.views.decorators.csrf import csrf_exempt
import json
# Create your views here.


def get_device_status(request):
    """
    Returns the status of the device. The status is obtained from the first device
    in the `Device` model.

    Args:
        request (HttpRequest): A Django HttpRequest object representing the request
            that triggered this view.

    Returns:
        JsonResponse: A JSON response containing the status of the device. The status
            is returned as a boolean value wrapped in a JSON object with a "status"
            key.

    Raises:
        None
    """
    device = Device.objects.all()[0]
    return JsonResponse({"status": device.is_inited()})

@csrf_exempt
def init_device_parameters(request):
    """
    Initializes the parameters of the device. The parameters are extracted from the
    POST data of the request and are used to call the `initDevice` function. The
    `Device` object used in the `initDevice` function is obtained from the first
    `Device` object in the model.

    Args:
        request (HttpRequest): A Django HttpRequest object representing the request
            that triggered this view.

    Returns:
        JsonResponse: A JSON response indicating the success of the initialization.
            The response is a JSON object with a single key "status" whose value is
            "success".

    Raises:
        None
    """
    device = Device.objects.all()[0]
    if device.is_inited():
        return JsonResponse({"status": "succes"})
    data = request.POST
    id = data["id"].upper()
    lte = data["lte"]
    ble = data["ble"]
    wifi = data["wifi"]
    deviceType = data["deviceType"]
    initDevice(id, lte, ble, wifi, deviceType)
    return JsonResponse({"status": "succes"})


def get_filter_status(request):
    """
    Returns the status of the air, particule, and UV filters. The filters are
    obtained from the respective `Filter` models and are serialized using their
    respective `Serializer` classes.

    Args:
        request (HttpRequest): A Django HttpRequest object representing the request
            that triggered this view.

    Returns:
        JsonResponse: A JSON response containing the status of the air, particule, and
            UV filters. The filters are returned as JSON objects wrapped in a JSON
            object with keys "air", "particule", and "UvFilter".

    Raises:
        AirFilter.DoesNotExist: If no `AirFilter` object exists in the model.
        ParticuleFilter.DoesNotExist: If no `ParticuleFilter` object exists in the model.
        UvFilter.DoesNotExist: If no `UvFilter` object exists in the model.
    """
    air = AirFilter.objects.get(id=1)
    particule = ParticuleFilter.objects.get(id=1)
    uv = UvFilter.objects.get(id=1)
    return JsonResponse({
        "air": AirFilterSerializer(air).data,
        "particule": ParticuleFilterSerializer(particule).data,
        "UvFilter": UvFilterSerializer(uv).data,
    })
