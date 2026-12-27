# Author: Ala Rmida
from ..models import (Device, AirFilter,
                      ParticuleFilter, Mineralizer, UvFilter,
                      ResineFilter, productionTotal)
from ..serializers import CreateSensorSerializer
import logging

logger = logging.getLogger()

class initDevice:
    """
    A class representing an IoT device that has sensors and filters.

    :param id: An integer representing the device ID.
    :type id: int
    :param lte: A boolean indicating if the device is using LTE.
    :type lte: bool
    :param ble: A boolean indicating if the device is using Bluetooth Low Energy (BLE).
    :type ble: bool
    :param wifi: A boolean indicating if the device is using Wi-Fi.
    :type wifi: bool
    :param deviceType: A string representing the type of device.
    :type deviceType: str
    """
    LIST_SENSORS = ["TT1", "TT2", "WL", "HT1", "LEVEL", "OTH1", "OTH2"]
    def __init__(self, id: int, lte: bool, ble: bool, wifi: bool, deviceType: str) -> None:
        """
        Initializes the device by configuring its filters and sensors.

        :param id: An integer representing the device ID.
        :type id: int
        :param lte: A boolean indicating if the device is using LTE.
        :type lte: bool
        :param ble: A boolean indicating if the device is using BLE.
        :type ble: bool
        :param wifi: A boolean indicating if the device is using Wi-Fi.
        :type wifi: bool
        :param deviceType: A string representing the type of device.
        :type deviceType: str
        """

        logger.info("configuring device")
        self.__configure_device(id, lte, ble, wifi, deviceType)
        logger.info("configuring filters")
        self.__configure_filters()
        logger.info("configuring sensors")
        self.__configure_sensors()

    def __configure_filters(self) -> None:
        """
        Configures the filters of the device.
        """

        AirFilter.objects.create(reliability=10000).save()
        UvFilter.objects.create(reliability=10000).save()
        UvFilter.objects.create(reliability=10000).save()
        ParticuleFilter.objects.create(reliability=5000).save()
        Mineralizer.objects.create(reliability=5000).save()
        ResineFilter.objects.create(reliability=5000).save()
        productionTotal.objects.create().save()

    def __configure_device(self, id: int, lte: bool, ble: bool, wifi: bool, deviceType: str) -> None:
        """
        Configures the device with the given parameters.

        :param id: An integer representing the device ID.
        :type id: int
        :param lte: A boolean indicating if the device is using LTE.
        :type lte: bool
        :param ble: A boolean indicating if the device is using BLE.
        :type ble: bool
        :param wifi: A boolean indicating if the device is using Wi-Fi.
        :type wifi: bool
        :param deviceType: A string representing the type of device.
        :type deviceType: str
        """

        dev = Device.objects.all()[0]
        dev.init_device(id=id, ble=ble, lte=lte, wifi=wifi, deviceType=deviceType)

    def __configure_sensors(self) -> None:
        """
        Configures the sensors of the device.
        """

        for sensorName in self.LIST_SENSORS:
            CreateSensorSerializer().create({"name": sensorName})


