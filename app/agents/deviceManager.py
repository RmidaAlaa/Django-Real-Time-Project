# Author: Ala Rmida
from .serverCommunication import WebSocketClient
from ..sensors import Sensors
from .alarm import AlarmHandler, SensorAlarmStatus
import time
from ..models import (Device, Expander, job, CompressorJob,
                      AirFilter, UvFilter, ParticuleFilter,
                      Mineralizer, ResineFilter,
                      productionTotal)
from threading import Thread
import json
import _thread as thread
from .utils import deviceCalibration
import logging
from .logFormater import CustomFormatter
from django.db.models.signals import pre_save
from django.dispatch import receiver
from django.core.mail import send_mail
from .bleAgent import *
from .constants import *
from .userInterraction import Sonor
from .deviceState import Status, AlarmSensor, AlarmStatus
from .utils import get_ip_address


logger = logging.getLogger()
logger.setLevel(logging.DEBUG)

# create console handler with a higher log level
ch = logging.StreamHandler()
ch.setLevel(logging.INFO)

ch.setFormatter(CustomFormatter())

logger.addHandler(ch)

POWER_EVENTS = {
    "power": "o",
    "fan": "f",
    "pump": "p",
    "compressor": "c",
    "expander": "x"
}
RELOAD = False


@receiver(pre_save, sender=Device)
def my_handler(sender, **kwargs):
    """
    signal handler that listens for the pre_save signal sent by a Device object
    Reloads the application when a Device object is about to be saved to the database.

    Args:
        sender (Type[Device]): The class of the object that is sending the signal.
        **kwargs (Any): Keyword arguments passed to the function.

    Returns:
        None.

    Raises:
        None.
    """
    global RELOAD
    RELOAD = True


class DeviceManager:
    """
    Class for managing device and its sensors.

    Attributes:
    -----------
    __connected : bool
        A private flag representing if the device is connected to the server or not.
    __live : bool
        A private flag representing if the device live is on or not.
    __synchronized : bool
        A private flag representing if the device's data is synchronized with the server or not.
    last_checked : float
        Time in seconds since the epoch representing the last time the device was checked.
    __machineStatus : Status
        A private attribute representing the current status of the device.
    __AlarmStatus : AlarmStatus
        A private attribute representing the current alarm status of the device.
    manual_pump : bool
        A boolean flag indicating if the pump is set to manual mode or not.
    device : Device
        An instance of the `Device` model.
    expander : Expander
        An instance of the `Expander` model.
    __AlarmSensor : AlarmSensor
        A private attribute representing the current alarm status of the device's sensors.
    started_liquid : Optional[float]
        A float indicating the time in seconds since the epoch when liquid was started on the device.
    service_liquid_status : bool
        A boolean flag indicating if the liquid service is on or off.

    Methods:
    --------
    ******
    """

    def __init__(self):
        """Initializes the device manager object.

        Attributes:
            __connected (bool): Indicates whether the device is connected to the server or not.
            __live (bool): Indicates whether the device is currently running or not.
            __syncronized (bool): Indicates whether the device is synchronized with the server or not.
            last_checked (float): Timestamp of the last time the device was checked.
            __machineStatus (Status): The current status of the device.
            __AlarmStatus (AlarmStatus): The current alarm status of the device.
            manual_pump (bool): Indicates whether the device is using manual pump mode or not.
            device (Device): The device object representing the device.
            expander (Expander): The expander object representing the device.
            __AlarmSensor (AlarmSensor): The current alarm sensor status of the device.
            started_liquid (float): Timestamp of the last time the liquid flow started.
            service_liquid_status (bool): Indicates whether the liquid service is running or not.
        """
        self.__connected = False
        self.__live = False
        self.__syncronized = False
        self.last_checked = time.time()
        self.__machineStatus = Status.isInitializing
        self.__AlarmStatus = AlarmStatus.isSAFE
        self.manual_pump = False
        # self.sonor = Sonor()
        if not len(Expander.objects.all()):
            Expander.objects.create(current_position=15).save()
        if not len(Device.objects.all()):
            Device.objects.create().save()
        self.device = Device.objects.all()[0]
        self.expander = Expander.objects.all()[0]
        self.__AlarmSensor = AlarmSensor.isSAFE
        self.started_liquid = None
        self.service_liquid_status = False
        self.is_recycling_duty = False
        self.starting_liquid_service = 0
        self.UV_auto_ignition_timer = 0
        self.UV_auto_stop_timer = 0
        self.autoIgnition = False
        self.defrosting_now = False
        self.frost_identified = False
        
    def start_sensors(self):
        """
        Starts the sensors and the sensor thread.

        Returns:
            None

        Raises:"
        """
        self.last_reading = {}
        self.sensors = Sensors()
        self.sensors.init()
        self.sensors.get_device_current_state = self.get_device_current_state
        self.sensors.restart_previous_state = self.restart_previous_state
        sensorThread = Thread(target=self.sensors.readings)
        sensorThread.start()

    def start_device(self):
        """
        Starts the device by setting up connections to the server and peripherals, and initializing the AlarmHandler.
        If the device is connected via LTE or WiFi, a WebSocketClient is created to establish a connection with the server
        and a UART peripheral is created to communicate with the BLE device. If successful, a separate thread is started for
        each of these connections. The currentJob and currentCompressorJob are set to None.

        Returns:
        --------
        None

        Raises:
        -------
        None : No exceptions are raised.

        """
        if self.device.isLte or self.device.isWifi:
            server_url = "ws://cloud.example.com/ws/device_{}/device/".format(
                self.device.deviceId)
            self.ws = WebSocketClient(logger, server_url)
            self.ws.on_message = self.on_message
            self.ws.on_open = self.on_open
            self.ws.handle_connection_status = self.connection_change
            self.ws.connect()
            clientThread = Thread(target=self.ws.start)
            clientThread.start()
            UARTDevice.uart_write = self.handle_ble_msg
            UARTDevice.uart_read = self.publish_ble_value
            ble_uart = peripheral.Peripheral(list(adapter.Adapter.available())[
                                             0].address, local_name=self.device.deviceId)
            ble_uart.add_service(srv_id=1, uuid=UART_SERVICE, primary=True)
            ble_uart.add_characteristic(srv_id=1, chr_id=1, uuid=RX_CHARACTERISTIC,
                                        value=[], notifying=False,
                                        flags=[
                                            'write', 'write-without-response'],
                                        write_callback=UARTDevice.uart_write,
                                        read_callback=None,
                                        notify_callback=None)
            ble_uart.add_characteristic(srv_id=1, chr_id=2, uuid=TX_CHARACTERISTIC,
                                        value=[], notifying=False,
                                        flags=['notify', 'read'],
                                        notify_callback=UARTDevice.uart_notify,
                                        read_callback=UARTDevice.uart_read,
                                        write_callback=None)

            ble_uart.on_connect = UARTDevice.on_connect
            ble_uart.on_disconnect = UARTDevice.on_disconnect
            bleThread = Thread(target=ble_uart.publish)
            bleThread.start()
        alarmHandler = AlarmHandler()

        self.currentJob = None
        self.currentComressorJob = None

    def get_device_current_state(self):
        """
        Returns the current state of the device as a dictionary.

        Raises :
            None
        Returns:
        - A dictionary containing the following keys and their corresponding values:
            - "MODE" : str - The current mode of the device (e.g. "PRODUCTIVE").
            - "COMPRESSOR" : bool - Whether the device's compressor is currently running.
            - "WORKING" : bool - Whether the device is currently working.
            - "VALVE" : int - The current position of the device's expander valve.
            - "STATUS" : str - The current status of the device (e.g. "isInitializing").
            - "ALARM" : str - The current alarm status of the device (e.g. "isSAFE").
            - "SENSORS" : str - The current sensor status of the device (e.g. "isSAFE").
        """
        return {
            "MODE": "PRODUCTIVE",
            "COMPRESSOR": self.device.compressor,
            "WORKING": self.device.power,
            "VALVE": self.expander.current_position,
            "STATUS": self.__machineStatus.value,
            "ALARM": self.__AlarmStatus.value,
            "SENSORS": self.__AlarmSensor.value
        }

    def get_alarm_status(self):
        """
        Returns the current alarm status of the device.

        Returns:
        --------
        str:
            The current alarm status of the device.

        Raises:
        -------
        None
        """
        if self.__machineStatus == Status.isDiagnostic :
            return self.__machineStatus.value
        return self.__AlarmStatus.value
    
    def reset_alarm_status(self):
        self.__AlarmStatus = AlarmStatus.isSAFE
        self.__AlarmSensor = AlarmSensor.isSAFE
    
    def get_sensor_alarm_status(self):
        return self.__AlarmSensor.value
    
    def has_major_alarm(self):
        """
        Check if the device has a major alarm.

        Returns:
            A boolean indicating whether the device has a major alarm (True) or not (False).
        """
        if self.__machineStatus in (Status.isCritical,):
            return True
        else:
            return False

    def publish_ble_value(self):
        """
        Publishes the current readings of the sensors and the device status to BLE.
        Returns Bytes
            the JSON-encoded data as bytes.

        Raises:
        - ValueError: if the data cannot be JSON-encoded.
        """
        value = []
        d = self.device.get_device_status()
        d["pump"] = self.service_liquid_status
        data = {
            "sensors": self.sensors.currentReadings,
            "device": d
        }
        strtemp = json.dumps(data)
        time.sleep(1)
        return strtemp.encode()

    def handle_ble_msg(self, value, options):
        """
        Handle incoming messages received from a Bluetooth Low Energy device.

        Args:
            value (bytes): The message received, encoded as bytes.
            options (dict): Optional settings for the message.

        Raises:
            None

        Returns:
            None
        """
        value = bytes(value).decode('utf-8')
        if value=='WS':
            self.start_liquid_service()
        elif value=='ws':
            self.stop_liquid_service()
        else:
            self.sensors.sendSerial(value)

    def connection_change(self, value):
        """
        Updates the device's connected status in the database and saves the changes.

        Args:
            value (bool): The new connection status value.

        Returns:
            None
        """
        self.device.connected = value
        self.device.save()

    def init_device_parameters(self):
        """
        Initializes the device parameters by waiting for valid temperature and humidity sensor readings and calculating
        the absolute humidity, saturation temperature, and condensation temperature.

        Raises:
            None.

        Returns:
            None.
        """
        logger.debug("waiting for sensor infos")
        start_time = time.time()
        while not ((self.sensors.valid_sensor_reading('HT1') and
                   self.sensors.valid_sensor_reading('TT1'))):
            if time.time() - start_time > CHECK_TIMEOUT:
                self.__machineStatus = Status.isAlarm
                self.__AlarmSensor = AlarmSensor.DHT
                self.__AlarmStatus = AlarmStatus.damagedSensor
                logger.warning("Cannot get a valid temperature and humidty blocking machine retrying in 3 seconds!")
                time.sleep(3)

        self.absolute_humidity = deviceCalibration.get_absolute_humidity(
            self.sensors.get_sensor_value("TT1"),
            self.sensors.get_sensor_value("HT1")
        )
        self.saturation_temperature = deviceCalibration.get_saturation_temperature(
            self.absolute_humidity
        )
        self.condensation_temperature = self.saturation_temperature - 5  # TODO make it param
        logger.info("DEW POINT IS " + str(self.condensation_temperature) + "°C !")

    def change_mode(self, mode):
        """
        Changes the mode of the device.

        Args:
            mode (str): The mode to change the device to.

        Raises:
            ValueError: If the mode argument is not one of the allowed modes.

        Returns:
            None
        """
        self.device.change_mode(mode)
        self.mode = mode

    def change_status(self, status):
        """
        Change the status of the device.

        Args:
            status (Status): The new status of the device.

        Raises:
            None.

        Returns:
            None.
        """
        self.device.status = status
        self.device.save()

    def open_expander(self, steps):
        """
        Open the expander valve a certain number of steps.

        Args:
            steps (int): The number of steps to open the valve.

        Raises:
            None.

        Returns:
            None.
        """
        for i in range(steps):
            self.sensors.sendSerial('X')
            time.sleep(0.5)

    def start_uv1(self):
        """
        Start UV light 1.

        Args:
            None.

        Raises:
            None.

        Returns:
            None.
        """
        self.sensors.sendSerial('V')

    def stop_uv1(self):
        """
        Stop UV light 1.

        Args:
            None.

        Raises:
            None.

        Returns:
            None.
        """
        self.sensors.sendSerial('v')

    def start_uv2(self):
        """
        Start UV light 2.

        Args:
            None.

        Raises:
            None.

        Returns:
            None.
        """
        self.sensors.sendSerial('K')

    def stop_uv2(self):
        """
        Stop UV light 2.

        Args:
            None.

        Raises:
            None.

        Returns:
            None.
        """
        self.sensors.sendSerial('k')

    def start_w1(self):
        """
        Start electric valve 1.

        Args:
            None.

        Raises:
            None.

        Returns:
            None.
        """
        self.sensors.sendSerial('W')

    def stop_w1(self):
        """
        Stop electric valve 1 .

        Args:
            None.

        Raises:
            None.

        Returns:
            None.
        """
        self.sensors.sendSerial('w')

    def start_w2(self):
        """
        Stop electric valve 2.

        Args:
            None.

        Raises:
            None.

        Returns:
            None.
        """
        self.sensors.sendSerial('S')

    def stop_w2(self):
        """
        Stop electric valve 2.

        Args:
            None.

        Raises:
            None.

        Returns:
            None.
        """
        self.sensors.sendSerial('s')

    def start_w3(self):
        """
        start electric valve 3.

        Args:
            None.

        Raises:
            None.

        Returns:
            None.
        """
        self.sensors.sendSerial('A')

    def stop_w3(self):
        """
        Stop electric valve 3.

        Args:
            None.

        Raises:
            None.

        Returns:
            None.
        """
        self.sensors.sendSerial('a')

    def close_expander(self, steps):
        """
        Close expander valve by sending 'x' to the sensors `sendSerial` method.
        
        Args:
        - steps (int): number of times to send the 'x' command to the sensors.

        Raises:
        - None.
        
        Returns:
        - None.
        """
        for i in range(steps):
            self.sensors.sendSerial('x')
            time.sleep(0.5)

    def start_machine(self):
        """
        Start the machine by sending the 'power' event in uppercase to the sensors `sendSerial` method, 
        and also updates the device status to 'running'.
        
        Raises:
        - None.
        
        Returns:
        - None.
        """
        self.sensors.sendSerial(POWER_EVENTS["power"].upper())
        self.device.fan = True
        self.device.compressor = True
        self.device.power = True
        self.device.save()

    def stop_machine(self):
        """
        Stop the machine by sending the 'power' event in lowercase to the sensors `sendSerial` method, 
        and also updates the device status to 'idle'.
        
        Raises:
        - None.
        
        Returns:
        - None.
        """
        self.sensors.sendSerial(POWER_EVENTS["power"].lower())
        self.device.stop_device()
        
    def stop_power(self):
        """
        What is this doing?
        
        """
        self.sensors.sendSerial(POWER_EVENTS["power"].lower())
        
    def start_pump(self):
        """
        Start the pump by sending the 'pump' event in uppercase to the sensors `sendSerial` method, 
        and also updates the pump status to 'running'.
        
        Raises:
        - None.
        
        Returns:
        - None.
        """
        self.sensors.sendSerial(POWER_EVENTS["pump"].upper())
        self.device.start_pump()

    def stop_pump(self):
        """
        Stop the pump by sending the 'pump' event in lowercase to the sensors `sendSerial` method, 
        and also updates the pump status to 'idle'.
        
        Raises:
        - None.
        
        Returns:
        - None.
        """
        self.sensors.sendSerial(POWER_EVENTS["pump"].lower())
        self.device.stop_pump()

    def start_liquid_service(self):
        """
        Starts the liquid service by sending the appropriate commands to the sensors, 
        and also updates the liquid service status and the amount of produced volume.
        
        Raises:
        - None.
        
        Returns:
        - None.
        """
        self.started_liquid = self.sensors.get_sensor_value("WL")
        self.start_uv2()
        time.sleep(0.1)
        self.start_w3()
        self.starting_liquid_service = time.time()
        self.service_liquid_status = True

    def stop_liquid_service(self):
        """
        Stops the liquid service by sending the appropriate commands to the sensors, 
        and also updates the liquid service status and the amount of produced volume.
        
        Raises:
        - None.
        
        Returns:
        - None.
        """
        self.stop_w3()
        time.sleep(0.1)
        if not self.device.pump:
            self.stop_uv2()
            logger.info("UV FILTER STOPPED !")
        else:
            logger.info("LIQUID TREATMENT ONGOING ! UV FILTER NOT STOPPED !")
        self.calculate_produced_volume(self.started_liquid)
        self.service_liquid_status = False

    def working_process(self) -> None:
        """
        Controls the working process of the device based on temperature readings from the sensors.

        If the valve temperature is below the defrost temperature and the condensation temperature is greater than the valve temperature plus 12,
        opens the expander valve and increases the current position of the expander valve. 
        If the current position of the expander valve is greater than 15, stops the compressor and ends the current compressor job.
        If the condensation temperature is less than the valve temperature plus 4 and the compressor is currently off, starts the compressor and creates a new compressor job.
        Returns
        time object : the current time.
        """
        valve_temperature = self.sensors.get_sensor_value("TT2")
        if valve_temperature < DEFROST_TEMPERATURE:
            if self.device.compressor :
                if (not self.frost_identified) and (not self.defrosting_now):
                    self.check_time = time.time()
                    self.frost_identified = True
                if (time.time() - self.check_time > COMPRESSOR_TIME_ON) and (self.frost_identified) and (not self.defrosting_now) :
                    self.sensors.sendSerial(POWER_EVENTS["compressor"].lower())
                    self.device.compressor = False
                    self.check_time = time.time()
                    self.defrosting_now = True
        else:
            if self.frost_identified and (not self.defrosting_now):
                self.frost_identified = False
        if (self.defrosting_now) and (self.frost_identified) and ((time.time() - self.check_time) > COMPRESSOR_TIME_OFF) :
                self.sensors.sendSerial(POWER_EVENTS["compressor"].upper())
                self.device.compressor = True
                self.check_time = time.time()
                self.defrosting_now = False
                self.frost_identified = False

          
        """ if valve_temperature < DEFROST_TEMPERATURE:
            if valve_temperature < self.condensation_temperature - 5:
                logger.info(
                    "Valve tempreture is way below condensation temperature opening valve")
                if self.expander.current_position < 15:
                    logger.warning("OPENING EXPANDER")
                    self.open_expander(1)
                    self.expander.change_position(
                        self.expander.current_position + 1)

                else:
                    logger.info(
                        "LOW EXPANDER VALVE TEMPERETURE DETECTED, STOPPING COMPRESSOR")
                    self.device.stop_compressor()
                    self.sensors.sendSerial(POWER_EVENTS["compressor"].lower())
                
        elif self.condensation_temperature < (valve_temperature + 5) :
            logger.debug(
                "CONDENSATION TEMPERETURE IS < THAN VALVE TEMPERATURE")

            if self.device.compressor == True:
                if self.expander.current_position > 2:
                    logger.info("CLOSING EXPANDER VALVE")
                    self.close_expander(1)
                    self.expander.change_position(
                        self.expander.current_position - 1)
            else:
                self.sensors.sendSerial(POWER_EVENTS["compressor"].upper())
        return time.time() """

    def custom_regulation(self, compressorState: bool, check_time: float) -> tuple[bool, float]:
        """
        Regulates the device based on the compressor state and check time.

        Args:
        compressorState (bool): The state of the compressor.
        check_time (float): The last time the compressor was checked.

        Returns:
        tuple[bool, float]: A tuple containing the new state of the compressor and the time of the check.

        Raises:
        None
        """
        if self.sensors.get_sensor_value("TT2") < DEFROST_TEMPERATURE:
            if compressorState:
                if (time.time() - check_time) > DEFROST_CHECKOUT_TIME:
                    logger.info(
                        "LOW EXPANDER VALVE TEMPERETURE DETECTED, STOPPING COMPRESSOR")
                    self.device.stop_compressor()
                    self.sensors.sendSerial(POWER_EVENTS["compressor"].lower())
                    return False, time.time()
                else:
                    return True, check_time
        elif not compressorState:
            if (time.time() - check_time) > DEFROST_TIME:
                self.device.start_compressor()
                self.sensors.sendSerial(POWER_EVENTS["compressor"].upper())
                return True, time.time()
        else:
            return compressorState, check_time
        
    def periodic_defrost(self, compressor_state, check_time):
        if compressor_state == True :
            if time.time() - check_time > COMPRESSOR_TIME_ON :
                self.sensors.sendSerial(POWER_EVENTS["compressor"].lower())
                compressor_state = False
                check_time = time.time()
        elif time.time() - check_time > COMPRESSOR_TIME_OFF :
            self.sensors.sendSerial(POWER_EVENTS["compressor"].upper())
            compressor_state = True
            check_time = time.time()
        return compressor_state, check_time

    def empty_tank(self) -> None:
        """
        Drains the liquid tank by running the w2 pump until the liquid level sensor reads 0.

        Returns: 
            None

        Raises:
            None
        """
        self.start_w2()
        time.sleep(1)
        while ((self.sensors.get_sensor_value("WL") > 0)):
            # wait to empty tank
            pass
        logger.info("Counting 20 seconds to close EV2!")
        time.sleep(20)
        self.stop_w2()
        logger.info("EV2 closed!")
        time.sleep(1)

    def empty_collector(self) -> None:
        """
        Empties the collector by starting the UV1 light, w1 pump, and main pump, then waiting until the collector is empty
        or the liquid level sensor reads the maximum liquid pressure. Stops the pumps and UV1 light when complete.

        Returns:
            None

        Raises:
            None
        """
        self.start_uv1()
        time.sleep(1)
        self.start_w1()
        time.sleep(1)
        self.start_pump()
        time.sleep(1)
        while (self.sensors.get_sensor_value("LEVEL") != LOW_COLLECTOR) and (self.sensors.get_sensor_value("WL") < MAX_LIQUID_PRESSURE):
            # block the machine untill all liquid in collector is pumped or tank is full
            pass
        self.stop_pump()
        time.sleep(1)
        self.stop_w1()
        time.sleep(1)
        self.stop_uv1()
        time.sleep(1)

    def liquid_recycling_duty(self) -> None:
        """
        Checks if the liquid level sensor reads above 1. If so, drains the tank and collector using the `empty_tank()` and
        `empty_collector()` methods.

        Returns:
            None

        Raises:
            None
        """
        if (self.sensors.get_sensor_value("WL") > 0):
            self.empty_tank()
            self.empty_collector()

    def get_filters_status(self) -> dict:
        """
        Get the status of all filters.

        Returns:
            A dictionary with the status of all filters.

        Raises:
            None
        """
        air = AirFilter.objects.last()
        particule = ParticuleFilter.objects.last()
        uv1 = UvFilter.objects.get.all()[0]
        uv2 = UvFilter.objects.all()[1]
        minerilizerFilter = Mineralizer.objects.last()
        resine = ResineFilter.objects.last()
        return {"air": air.get_filter_status(),
                "particule": particule.get_filter_status(),
                "uv1": uv1.get_filter_status(),
                "uv2": uv2.get_filter_status(),
                "minerilizer": minerilizerFilter.get_filter_status(),
                "risine": resine.get_filter_status()
                }

    def has_filter_alarm(self) -> bool:
        """
        Check if there is a filter alarm.

        Returns:
            True if there is a filter alarm, False otherwise.

        Raises:
            None
        """
        air = AirFilter.objects.last()
        particule = ParticuleFilter.objects.last()
        uv = UvFilter.objects.all()[0]
        uv2 = UvFilter.objects.all()[1]
        minerilizerFilter = Mineralizer.objects.last()
        resine = ResineFilter.objects.last()
        if not(air.check_filter() and particule.check_filter() and
               uv.check_filter() and minerilizerFilter.check_filter() and
               resine.check_filter() and uv2.check_filter()):
            return True
        return False

    def check_OTH_filters(self) -> None:
        """
        Check if the OTH filters are working properly. If not, stop all the device operations and set the machine status as
        critical. Log a message about the damaged filters and wait for 30 seconds before retrying. If the filters are safe
        again, initialize the device parameters and set the machine status as initializing.

        Raises:
            None.

        Returns:
            None.
        """
        # if (not(self.sensors.get_sensor_value("OTH1") and
        #         self.sensors.get_sensor_value("OTH2"))):
        #     self.stop_all()
        #     self.__machineStatus = Status.isCritical
        #     self.__AlarmSensor = AlarmSensor.inValidOTH
        #     self.__AlarmStatus = AlarmStatus.damagedFilter
        #     logger.critical(
        #         "UV FILTERS ARE DAMAGED ... RETRING IN 30 SECONDS...")
        #     while (True):
        #         if((self.sensors.get_sensor_value("OTH1") and
        #            self.sensors.get_sensor_value("OTH2"))):
        #             if (self.sensors.get_sensor_value("OTH1") and
        #                     self.sensors.get_sensor_value("OTH2")):
        #                 self.__machineStatus = Status.isInitializing
        #                 logger.info(
        #                     "UV FILTERS ARE SAFE COMPLETING WORK PROCESS")
        #                 self.init_device_parameters()
        #                 break
        #         time.sleep(30)
        #         logger.critical(
        #             "UV FILTERS ARE DAMAGED ... RETRING IN 30 SECONDS...")
        #     self.__machineStatus = Status.isInitializing
        #     self.__AlarmSensor = AlarmSensor.isSAFE
        #     self.__AlarmStatus = AlarmStatus.isSAFE
        pass

    def calculate_produced_volume(self, started_liquid_pressure: float) -> None:
        """
        Calculate the amount of volume produced by the device based on the difference between the started liquid pressure
        and the current liquid level sensor value. Update the production count accordingly.

        Args:
            started_liquid_pressure (float): The pressure of the liquid when the device started the production process.

        Raises:
            None.

        Returns:
            None.
        """
        liquid_litters = ((started_liquid_pressure -
                         self.sensors.get_sensor_value("WL")) / 100) * MAX_TANK_LITERS
        productionTotal.objects.all()[0].count(liquid_litters*100)

    def add_uv_working_hours(self, uv_index: int, start_time: float, end_time: float) -> None:
        """
        Add the amount of time (in minutes) that the UV filter with the given index worked between the start and end time
        to the working hours count of that filter. Save the updated count to the database.

        Args:
            uv_index (int): The index of the UV filter to update.
            start_time (datetime): The start time of the UV filter operation.
            end_time (datetime): The end time of the UV filter operation.

        Raises:
            No exception is raised.

        Returns:
            None.
        """
        uv = UvFilter.objects.filter.all()[index]
        uv.working += ((end_time - start_time) / 60)
        uv.save()

    def add_recycling_working_litters(self, tank_liquid_perssure: float) -> None:
        """
        Calculate the amount of liquid processed by the particle filter and resin filter based on the tank liquid pressure and
        update their working hours count accordingly. Save the updated count to the database.

        Args:
            tank_liquid_perssure (float): The current liquid pressure in the device tank.

        Raises:
            No exception is raised.

        Returns:
            None.
        """
        liquid_litters = (tank_liquid_perssure / 10) * MAX_TANK_LITERS
        partical_filter = ParticuleFilter.objects.last()
        resine = ResineFilter.objects.last()
        partical_filter.working += liquid_litters
        resine.working += liquid_litters
        partical_filter.save()
        resine.save()

    def stop_all_liquid(self):
        """
        Stops all the devices of the liquid treatment system.
        """
        self.stop_pump()
        time.sleep(0.1)
        self.stop_uv1()
        time.sleep(0.1)
        self.stop_power()
        time.sleep(0.1)
        self.stop_uv2()
        time.sleep(0.1)
        self.stop_w1()
        time.sleep(0.1)
        self.stop_w2()
        time.sleep(0.1)
        self.stop_w3()
        time.sleep(0.1)

    def add_serving_working(self, liquid_pressure: float, start_time : float, end_time : float) -> None:
        """
        Adds the working hours for the mineralizer filter and UV filter, based on the amount of liquid served.

        Args:
        - liquid_pressure (float): The liquid pressure at the start of the liquid serving process.
        - start_time (datetime): The start time of the liquid serving process.
        - end_time (datetime): The end time of the liquid serving process.

        Raises:
        - ValueError: If the start time is after the end time.

        Returns:
        - None
        """
        if start_time > end_time:
            raise ValueError("The start time must be before the end time.")
        served_liquid = (
            (liquid_pressure - self.sensors.get_sensor_value("WL"))/10) * MAX_TANK_LITERS
        Mineralizer_filter = MineralizerFilter.objects.last()
        Mineralizer_filter += served_liquid
        Mineralizer.save()
        uv = UvFilter.objects.all()[2]
        uv.working += ((end_time - start)/60)
        uv.save()
    
    def restart_previous_state(self):
        if self.device.power:
            logger.info("RESTARTING PREVIOUS STATE")
            self.start_machine()
            self.change_status(True)
            self.currentJob = job()
            self.currentJob.save()
            self.currentComressorJob = CompressorJob(job=self.currentJob, working=True)
            self.currentComressorJob.save()
            logger.debug("WAITING FOR SYSTEM TO STABILIZE")
            self.__machineStatus = Status.isRunning
        else:
            self.change_status(False)
            self.__machineStatus = Status.isReadyToWork
        logger.debug("CHECKING FOR A VALID EXPANDER VALVE TEMPERATURE")
        """
        #COMMENTED TO AVOID BLOCKING PROCESSES
        start_time = time.time()
        while not self.sensors.valid_sensor_reading("TT2"):
            if (time.time() - start_time) > CHECK_TIMEOUT:
                self.__machineStatus = Status.isAlarm
                self.stop_power()
        """
        logger.info("EVAPORATION TEMPRETURE IS {}".format(self.sensors.get_sensor_value("TT2")) +"°C !")
        
    def OnDuty(self):
        """Starts the device's job and initializes its parameters.
    
        Raises:
        ------
        Exception: If the serial port is invalid or there is an issue with the device's filters.
        
        Returns:
        ------
        None
        
        """
        global RELOAD
        self.compressorStatus = True
        check_time = time.time()
        while not self.device.is_inited():
            if RELOAD:
                self.device = Device.objects.all()[0]
                RELOAD = False
        logger.info("DEVICE IS INITIALIZED!")
        self.start_sensors()
        logger.info("SENSORS STARTED!")
        self.start_device()
        logger.info("DEVICE STARTED!")
        self.stop_all_liquid()
        if self.has_filter_alarm():
            self.__machineStatus = Status.isCritical
            logger.critical(
                "DEVICE HAS INVALID FILTERS PLEASE CHECK FILTERS, RETRYING IN 3 SECONDS")
            while True:
                if not self.has_filter_alarm():
                    self.__machineStatus = Status.isUnConfigured
                    logger.info("FILTERS CHANGED ... STARTING JOB")
                    break
                time.sleep(3)
        else:
            logger.info("NO FILTER ALARM DETECTED!")
        while self.sensors.get_sensor_status() == AlarmSensor.invalidSerialPort:
            self.__machineStatus = Status.isCritical
            self.__AlarmStatus = AlarmStatus.invalidSerialPort
            logger.critical("Error comminucating with serial Port, Retrying in 3 sec")
            time.sleep(3)
        else:
            logger.info("SENSORS SERIAL PORT DETECTED!")
        #self.stop_pump()
        #logger.info("PUMP STOPPED")
        self.check_OTH_filters()
        logger.info("OTH FILTERS CHECKED!")
        logger.info("STARTING DEVICE JOB!")
        ##self.init_device_parameters()
        logger.debug("DEVICE INITIALIZED")
        self.__machineStatus = Status.isReadyToWork
        logger.debug("OPENING FULL EXPANDER")
        self.open_expander(15)
        self.expander.change_position(new_position=15)
        time.sleep(0.5)
        logger.debug("CHANGING EXPANDER TO 6/15")
        self.close_expander(6)
        self.expander.change_position(new_position=6)
        time.sleep(0.5)
        logger.info("GETTING SYSTEM PREVIOUS STATUS")
        logger.info("POWER : {} , FAN : {} , COMPRESSOR : {}".format(self.device.power,self.device.fan, self.device.compressor))
        time.sleep(0.5)
        self.restart_previous_state()
        notified = False
        stopped = False
        started_pump_job = 0
        last_liquid = 0
        self.starting_liquid_service = 0
        check = time.time()
        liquid_recycling_time = 0
        self.frost_identified = False
        self.defrosting_now = False
        tank_emptying_starting_time = 0
        while True:
            #To avoid the problem that the user forgets to turn off the dispensing service, after LIQUID_SERVICE_TIMEOUT, stop the liquid service
            #IF the time pass LIQUID_SERVICE_TIMEOUT, and the liquid service is activated, liquid service is automatically shut off
            if ((time.time() - self.starting_liquid_service) > LIQUID_SERVICE_TIMEOUT) and self.service_liquid_status:
                logger.info("LIQUID SERVICE TIMEOUT ! STOPPING LIQUID SERVICE !")
                self.stop_liquid_service()
            
            #This section is to avoid formation of biofilms inside the UV filters
            #Every UVFILTER_BETWEEN_AUTO_IGNITION seconds, all UV filters will turn ON for self cleaning
            if ((time.time() - self.UV_auto_stop_timer) > UVFILTER_BETWEEN_AUTO_IGNITION) and not self.autoIgnition:
                logger.info("UV FILTER AUTO IGNITION !")
                self.start_uv1()
                self.start_uv2()
                self.UV_auto_ignition_timer = time.time()
                self.autoIgnition = True

            #This section is to avoid formation of biofilms inside the UV filters
            #Checking liquid service and pump status is to avoir interference with these processes
            #After auto ignition of the UV filters for self cleaning, UV filters are switched OFF after UVFILTER_AUTO_IGNITION_DURATION
            if ((time.time() - self.UV_auto_ignition_timer) > UVFILTER_AUTO_IGNITION_DURATION) and self.autoIgnition:
                logger.info("UV FILTER AUTO STOP !")
                if not self.device.pump:
                    self.stop_uv1()
                if not self.service_liquid_status:
                    self.stop_uv2()
                self.UV_auto_stop_timer = time.time()
                self.autoIgnition = False
                
            if self.__machineStatus == Status.isDiagnostic :
                #self.stop_pump()
                time.sleep(0.1)
                while self.__machineStatus == Status.isDiagnostic : #block all operation untill the machine is off diagnostic mode
                    pass
            elif self.__machineStatus == Status.isInitializing : 
                self.stop_all_liquid()
                self.init_device_parameters()
                logger.debug("DEVICE INITIALIZED !")
                logger.debug("OPENING FULL EXPANDER POSITION 0/15 !")
                self.open_expander(15)
                self.expander.change_position(new_position=15)
                time.sleep(0.5)
                logger.debug("CHANGING EXPANDER TO POSITION 6/15 !")
                self.close_expander(6)
                self.expander.change_position(new_position=6)
                time.sleep(0.5)
                self.check_OTH_filters()
                self.__machineStatus = Status.isReadyToWork
                notified = False
                stopped = False
                started_pump_job = 0
                last_liquid = 0
                check = time.time()
                liquid_recycling_time = 0
            elif (time.time() - liquid_recycling_time > LIQUID_RECYCLING_PERIOD) and (self.sensors.get_sensor_value("WL") > 0) and not self.device.pump:
                ##TODO: also block dispensing here instead of only stopping it
                logger.info("LIQUID RECYCLING DUTY TIME. STARTING LIQUID RECYCLING !")
                self.is_recycling_duty = True
                logger.info("OPENING EV2 !")
                self.start_w2()
                liquid_recycling_time = time.time()
                tank_emptying_starting_time = time.time()
            else:
                if(time.time() - tank_emptying_starting_time > TANK_EMPTY_TIME) and self.is_recycling_duty:
                    logger.info("CLOSING EV2 ! ")
                    self.stop_w2()
                    time.sleep(5)
                    if(float(self.sensors.get_sensor_value("WL")) > 0.1):
                        logger.info("TANK NOT EMPTY YET ! OPENING EV2 AGAIN !")
                        self.start_w2()
                        tank_emptying_starting_time = time.time()
                    else:
                        logger.info("LEAVING THE PUMP DOING THE REST OF THE JOB !")
                        self.is_recycling_duty = False
                if self.sensors.get_sensor_value("WL") is not None:
                    if self.sensors.get_sensor_value("WL") > MAX_LIQUID_LEVEL and not self.is_recycling_duty:
                        try:
                            self.stop_machine()
                            time.sleep(0.5)
                            if notified == False:
                                logger.info("LIQUID LEVEL REACHED MAXIMUM ! STOPPING LIQUID PRODUCTION !")
                                self.stop_machine()
                                time.sleep(0.5)
                                logger.info("LIQUID PRODUCTION STOPPED !")
                                self.stop_pump()
                                time.sleep(0.5)
                                logger.info("PUMP STOPPED !")
                                self.stop_w1()
                                time.sleep(0.5)
                                logger.info("ELECTROVALVE EV1 CLOSED !")
                                self.stop_uv1()
                                time.sleep(0.5)
                                logger.info("UV FILTER UV1 STOPPED !")
                                stopped = True
                                logger.info("STOPPED WENT TRUE !")
                                self.__machineStatus = Status.isTankFull
                                logger.info("STATUS SWITHED TO TANK FULL !")
                                notified = True
                                logger.info("NOTIFIED !")
                                self.currentJob.end_job()
                                self.currentJob = None
                                logger.info("CURRENT JOB ENDED !")
                                self.currentComressorJob.end_job()
                                self.currentComressorJob = None
                                logger.info("COMPRESSOR JOB ENDED !")
                        except:
                            notified = True
                    elif self.sensors.get_sensor_value("WL") < LIQUID_LEVEL_RESTART and self.__machineStatus == Status.isTankFull and not self.is_recycling_duty and not self.device.pump and (float(self.sensors.get_sensor_value("WL")) > 1): 
                        logger.info("LIQUID LEVEL BELOW RESTART LEVEL ! RESTARTING LIQUID PRODUCTION !")
                        self.start_machine()
                        self.currentJob = job()
                        self.currentJob.save()
                        self.currentComressorJob = CompressorJob(job=self.currentJob, working=True)
                        self.currentComressorJob.save()
                        notified = False
                        stopped = False
                        self.__machineStatus = Status.isRunning
                if not self.manual_pump:
                    if (self.sensors.get_sensor_value("LEVEL") == HIGH_COLLECTOR) and (self.__AlarmStatus != AlarmStatus.inValidPump) and not self.is_recycling_duty and (float(self.sensors.get_sensor_value("WL")) <= MAX_LIQUID_LEVEL):
                        if not self.device.pump:
                            logger.info("LIQUID LEVEL REACHED, STARTING PUMP JOB !")
                            last_liquid = self.sensors.get_sensor_value("WL")
                            logger.info("STOPPING LIQUID SERVICE, IF ANY !")
                            logger.info("CLOSING EV3 !")
                            self.stop_w3()
                            time.sleep(0.5)
                            logger.info("STOPPING UV2 !")
                            self.stop_uv2()
                            time.sleep(0.5)
                            logger.info("STARTING UV1 !")
                            self.start_uv1()
                            time.sleep(0.5)
                            logger.info("OPENING EV1 !")
                            self.start_w1()
                            time.sleep(0.5)
                            logger.info("STARTING PUMP !")
                            self.start_pump()
                            started_pump_job = time.time()
                            logger.info("PUMP JOB STARTED !")
                        else:
                            if ( time.time() - started_pump_job > PUMP_KOed_TIME):
                                if (abs(last_liquid - float(self.sensors.get_sensor_value("WL"))) < 0.1 ):
                                    logger.info("LIQUID CIRCUIT ISSUE ! STOPPING PUMP !")
                                    self.stop_pump()
                                    time.sleep(0.5)
                                    self.stop_w1()
                                    time.sleep(0.5)
                                    self.stop_uv1()
                                    time.sleep(0.5)
                                    self.stop_machine()
                                    self.__AlarmStatus = AlarmStatus.inValidPump
                                    self.__machineStatus = Status.isCritical
                                else:
                                    last_liquid = self.sensors.get_sensor_value("WL")

                    elif (self.sensors.get_sensor_value("LEVEL") == HIGH_COLLECTOR and
                          self.__AlarmStatus == AlarmStatus.inValidPump and
                          self.__machineStatus != Status.isCritical):
                        logger.info("STOPPING MACHINE DUE TO PUMP DEFECT !")
                        self.stop_pump()
                        time.sleep(0.5)
                        self.stop_w1()
                        time.sleep(0.5)
                        self.stop_uv1()
                        time.sleep(0.5)
                        self.stop_machine()
                        logger.info("STOPPING MACHINE DUE TO PUMP DEFECT !")
                        self.__machineStatus = Status.isCritical
                    elif self.sensors.get_sensor_value("LEVEL") == LOW_COLLECTOR or (float(self.sensors.get_sensor_value("WL")) >= MAX_LIQUID_LEVEL):
                        if self.device.pump:
                            logger.info("LIQUID LEVEL DOWN, STOPPING PUMP !")
                            self.stop_pump()
                            time.sleep(0.5)
                            self.stop_w1()
                            time.sleep(0.5)
                            self.stop_uv1()

                if self.device.status and not(stopped) and self.__machineStatus not in [Status.isTankFull,
                                                                                        Status.isCritical,
                                                                                        Status.isStopped]:
                    self.__machineStatus = Status.isRunning
                    if (time.time() - check) > 60:
                        logger.info("CKECKING DEVICE PARAM / REGULATION MODE")
                        self.working_process()
                        check = time.time()

    # DEPRICATED : keeping this just for histrorically
    def start_duty(self) -> None:
        """
        Starts the device's duty by creating and saving a new job and compressor job.
        Logs the starting of the duty with relevant information.
        Sleeps for 30 seconds, then enters a loop to keep working on the job as long as the device is on.
        After the loop ends, saves and logs the ending of the compressor and main job.
        
        Raises:
            No explicit exceptions are raised.
        
        Returns:
            None.
        """
        if self.device.status:
            self.currentJob = job()
            self.currentJob.save()
            self.currentComressorJob = CompressorJob(
                job=self.currentJob, working=True)
            self.currentComressorJob.save()
            logger.info("STARTING DUTY\nCONDENSATION TEMPRETURE : {}, VALVE TEMPRETURE : {} ".format(
                self.condensation_temperature, self.sensors.get_sensor_value("TT2")))
            time.sleep(30)
            while self.device.status:
                self.working_process()
                time.sleep(30)
            logger.info("TERMINATING JOB")

            self.currentComressorJob.end_job()
            self.currentJob.end_job()
    # DEPRICATED : keeping this just for histrorically
    def check_defrot(self):
        """
        Checks the defrost condition of the device.
        If the valve temperature is less than -5 degree Celsius, calls the stop_comressor method.
        
        Raises:
            None
        
        Returns:
            None.
        """
        if self.sensors.get_sensor_value('TT2') < -5:
            self.stop_comressor()

    def handle_power_event(self, ws, event: str, message) -> None:
        """
        Handles the power events received from the client and executes the corresponding action based on the event.

        Args:
            ws (WebSocket): The WebSocket connection object.
            event (str): The type of power event.
            message (Union[str, int]): The value of the event.

        Raises:
            Exception: If there is an error switching power state.

        Returns:
            None
        """
        logger.debug("SWITCHING {} to {}".format(event, message))
        if event == "expander":
            if message != '0':
                message = int(message) - 1
            try:
                for i in range(abs(int(message)-self.expander.current_position)):
                    if int(message) > self.expander.current_position:
                        self.sensors.sendSerial(POWER_EVENTS[event].upper())
                        time.sleep(2)
                    else:
                        self.sensors.sendSerial(POWER_EVENTS[event].lower())
                        time.sleep(2)
                self.expander.change_position(int(message))

                ws.send(json.dumps({
                    'message': {"event": "expander_status",
                                "status": "Success",
                                "value": message},
                    'event': "expander_status",
                    "type": "status_message",

                }, default=str))
            except:
                ws.send(json.dumps({
                    'message': {"event": "expander_status",
                                "status": "Error",
                                "value": message},
                    'event': "expander_status",
                    "type": "status_message",

                }, default=str))
        elif message:
            # self.sonor.start_device()
            try:

                self.sensors.sendSerial(POWER_EVENTS[event].upper())
                if event == "pump":
                    self.manual_pump = True
                ws.send(json.dumps({
                        'message': {"event": event,
                                    "status": "Success",
                                    "value": message},
                        'event': "device_power",
                        "type": "status_message",

                        }, default=str))

            except Exception as e:
                self.sensors.init()
                ws.send(json.dumps({
                        'message': {"event": event,
                                    "status": "Error",
                                    "value": message},
                        'event': "device_power",
                        "type": "status_message"
                        }, default=str))
                return
        else:
            # self.sonor.stop_device()
            if event == "pump":
                self.manual_pump = False
            try:
                self.sensors.sendSerial(POWER_EVENTS[event].lower())
                ws.send(json.dumps({
                        'message': {"event": event,
                                    "status": "Success",
                                    "value": message},
                        'event': "device_power",
                        "type": "status_message",
                        }, default=str))
            except Exception as e:
                logger.critical("ERROR SWITCHING POWER STATE :" + str(e))
                self.sensors.init()
                ws.send(json.dumps({
                        'message': {"event": event,
                                    "status": "Error",
                                    "value": message},
                        'event': "device_power",
                        "type": "status_message"
                        }, default=str))
                return
        if event == "power":
            if message:
                self.device.start_device()
                self.change_status(True)
            else:
                self.device.stop_device()
                self.change_status(False)
        elif event == "fan":
            if message:
                self.device.start_fan()
            else:
                self.device.stop_fan()
        elif event == "pump":
            if message:
                logger.info("Starting pump manually !")
                self.device.start_pump()
            else:
                logger.info("Stopping pump manually !")
                self.device.stop_pump()

    def on_message(self, ws, message):
        data = json.loads(message)
        #logger.info("recieved msg " + message)
        event = data.get("event")
        messageType = data.get("type")
        message = data.get("message")
        try:
            if messageType != "status_message":
                if event == "diagnostic" :
                    if message == "on" :
                        self.onMantenance = True
                        self.__machineStatus = Status.isDiagnostic
                        logger.warning("Machine is under maintenance mode")
                    else : 
                        self.onMantenance = False
                        self.__machineStatus = Status.isInitializing
                        logger.warning("Machine is ready to work")
                if event == "live" and messageType != "device_message":
                    self.last_reading = {}
                    self.__live = message
                elif event == "syncData":

                    sensorsReadings = SensorsReadings.objects.all()
                    data = []
                    for reading in sensorsReadings:
                        data.append(SensorReadingsSerializer(reading).data)
                    ws.send(json.dumps({
                        'message': data,
                        'event': "data",
                        "type": "device_message"
                    }, default=str))
                elif event in POWER_EVENTS:
                    self.handle_power_event(ws, event, message)
                elif event == "checkAlarm":
                    device = Device.objects.all()[0]
                    currentAlarm = self.sensors.alarmHandler.get_all_alarm()
                    ip = get_ip_address()
                    ws.send(json.dumps({"event": "deviceIp",
                                        "type": "device_message",
                                        "message": ip}))
                    ws.send(json.dumps({
                        'message': {"event": "power",
                                    "status": "Success",
                                    "value": device.power},
                        'event': "device_power",
                        "type": "status_message",

                    }, default=str))
                    time.sleep(0.1)
                    ws.send(json.dumps({
                        'message': {"event": 'fan',
                                    "status": "Success",
                                    "value": device.fan},
                        'event': "device_power",
                        "type": "status_message",
                    }, default=str))
                    time.sleep(0.1)
                    ws.send(json.dumps({
                        'message': {"event": "pump",
                                    "status": "Success",
                                    "value": device.pump},
                        'event': "device_power",
                        "type": "status_message",
                    }, default=str))
                    time.sleep(0.1)
                    ws.send(json.dumps({
                        'message': {"event": "expander_status",
                                    "status": "Success",
                                    "value": self.expander.current_position},
                        'event': "expander_status",
                        "type": "status_message",
                    }, default=str))
                    time.sleep(0.1)
                    for sensorName in currentAlarm:

                        ws.send(json.dumps({
                            'message': {"sensor": sensorName,
                                        "status": currentAlarm[sensorName],
                                        "value": self.sensors.currentReadings.get(sensorName)},
                            'event': "alarm",
                            "type": "status_message"
                        }, default=str))

                        time.sleep(0.5)
                elif event == "updateAlarm":

                    self.sensors.alarmHandler.config_alarm(
                        message["sensor"], message)
                elif event == "change_mode":
                    print(message)
                    self.change_mode(message)
                elif event == "blockStatus":
                    print("klock status" + "\n"*10, message)
                    self.device.is_active = message
                    self.device.save()
        except Exception as e:
            ws.send(json.dumps({
                'message':  str(e),
                'event': "error",
                "type": "status_message"
            }, default=str))

    def on_open(self, ws) -> None:
        """
        Method to handle device websocket connection on opening.

        Args:
        - ws: WebSocketApp object, the websocket connection.

        Raises:
        - No explicit raises.

        Returns:
        - None.
        """
        def run(*args):
            self.last_reading = {}
            ws.send(json.dumps({"event": "online",
                                "type": "device_message",
                                "message": True}))

            lastAlarmStatus = {}
            logger.info("CONTTECTED TO SERVER  ")
            self.ws.handle_connection_status(True)
            while True:
                try:
                    if self.__live:
                        readings = self.sensors.currentReadings.copy()
                        to_send = {}
                        for sensor in readings:
                            if readings[sensor] is None:
                                if sensor not in self.last_reading.keys():
                                    to_send[sensor] = readings[sensor]
                                    self.last_reading[sensor] = readings[sensor]
                            else:
                                readings[sensor] = round(
                                    float(readings[sensor]), 1)
                                if sensor not in self.last_reading.keys():
                                    to_send[sensor] = readings[sensor]
                                    self.last_reading[sensor] = readings[sensor]
                                elif abs(readings[sensor] - self.last_reading.get(sensor)) > 0.5:
                                    to_send[sensor] = readings[sensor]
                                    self.last_reading[sensor] = readings[sensor]
                        for sensor in to_send.keys():
                            ws.send(json.dumps({
                                'message': {"sensor": sensor,
                                    "value": to_send[sensor]},
                                'event': "live",
                                "type": "device_message"
                            }))
                            time.sleep(1)
                        if self.__machineStatus != Status.isInitializing:
                            currentAlarm = self.sensors.alarmHandler.get_all_alarm().copy()
                            for sensorName in currentAlarm:
                                if currentAlarm[sensorName] != lastAlarmStatus.get(sensorName):
                                    if currentAlarm[sensorName] == SensorAlarmStatus.SAFE:
                                        logger.info("Alarm sensor {} STATUS : SAFE, value {}".format(sensorName,
                                                                                                     self.sensors.get_sensor_value(sensorName)))
                                    elif currentAlarm[sensorName] == SensorAlarmStatus.WARNING:
                                        logger.warning("Alarm sensor {} STATUS : WARNING, value {}".format(sensorName,
                                                                                                           self.sensors.get_sensor_value(sensorName)))
                                    elif currentAlarm[sensorName] == SensorAlarmStatus.ALARM:
                                        logger.critical("Alarm sensor {} STATUS : ALARM, value {}".format(sensorName,
                                                                                                          self.sensors.get_sensor_value(sensorName)))
                                    else:
                                        logger.critical(
                                            "Alarm sensor {} STATUS : DAMMAGED , value {}".format(sensorName, self.sensors.get_sensor_value(sensorName)))
                                    ws.send(json.dumps({
                                        'message': {"sensor": sensorName,
                                                    "status": currentAlarm[sensorName],
                                                    "value": self.sensors.currentReadings.get(sensorName)},
                                        'event': "alarm",
                                        "type": "status_message"
                                    }, default=str))
                                    lastAlarmStatus[sensorName] = currentAlarm[sensorName]
                                    time.sleep(0.5)
                    elif (time.time() - self.last_checked > 100):
                        readings = self.sensors.currentReadings

                        self.last_checked = time.time()
                        ws.send(json.dumps({
                                'message': readings,
                                'event': "syncData",
                                "type": "device_message"
                                }, default=str))

                    time.sleep(0.1)
                except Exception as e:
                    pass  # TODO : handle exception
            # ws.close()
            # ws.send(json.dumps({"message" :{"sender" : "device",
            #         "event" : "online",
            #         },
            #         "type"  : "device_message"}))
            print("thread terminating...")
        thread.start_new_thread(run, ())
