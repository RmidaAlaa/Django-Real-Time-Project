# Author: Ala Rmida
from ..serializers import SensorSerializer
from ..models import Sensor
from enum import Enum


class SensorAlarmStatus(Enum):
    SAFE = 0,
    WARNING = 1,
    ALARM = 2,
    DAMMAGED = 4


class AlarmHandler:
    """
    This class provides methods for handling sensor alarms. 
    Attributes:
    - listSensorsConfig (dict): a dictionary that maps a sensor's name to its alarm configuration.
    - __sensorAlarmStatus (dict): a private dictionary that maps a sensor's name to its current alarm status.

    Methods:
    - __init__(): constructs an instance of AlarmHandler and initializes the sensor dictionaries.
    - _initialize_sensor_dicts(): initializes the listSensorsConfig and __sensorAlarmStatus dictionaries.
    - check_component(): not implemented yet, returns None.
    - update_alarm_values(): reinitializes the sensor dictionaries.
    - config_alarm(sensor:str, config:dict) -> None: configures the alarm for a specific sensor.
    - check_sensor(sensor:str, value:float) -> bool: checks if a sensor's value is within the acceptable range.
    - check_alarm(sensorName:str, value:float) -> None: checks the alarm status of a specific sensor.
    - get_alarm_status(sensorName:str) -> dict: returns the alarm status of a specific sensor.
    - get_all_alarm() -> dict: returns the alarm status of all sensors.
    """

    def __init__(self) -> None:
        """
        Constructs an instance of AlarmHandler and initializes the sensor dictionaries.
        """
        self._initialize_sensor_dicts()

    def _initialize_sensor_dicts(self) -> None:
        """
        Initializes the listSensorsConfig and __sensorAlarmStatus dictionaries.
        """
        sensor_objects = Sensor.objects.all()
        self.listSensorsConfig = {obj.name: obj.get_alarm()
                                  for obj in sensor_objects}
        self.__sensorAlarmStatus = {
            obj.name: SensorAlarmStatus.SAFE for obj in sensor_objects}

    def check_component(self):
        """
        Not implemented yet, returns None.
        """
        return None

    def update_alarm_values(self) -> None:
        """
        Reinitializes the sensor dictionaries.
        """
        self._initialize_sensor_dicts()

    def config_alarm(self, sensor, config) -> None:
        """
        Configures the alarm for a specific sensor.

        Args:
        - sensor (str): the name of the sensor.
        - config (dict): the configuration dictionary.

        Returns:
        - None
        """
        sensor = Sensor.objects.filter(name=sensor).get()
        sensor.update_setup(config)
        self.listSensorsConfig[sensor.name] = sensor.get_alarm()

    def check_sensor(self, sensor, value) -> bool:
        """
        Checks if a sensor's value is within the acceptable range.

        Args:
        - sensor (str): the name of the sensor.
        - value (float): the sensor's value.

        Returns:
        - bool: True if the sensor value is within the acceptable range, False otherwise.
        """
        if 'TT' in sensor:
            if value < 80 and value > -25:
                return True
        elif 'HT' in sensor:
            if value < 100 and value > 0:
                return True
        elif 'PT' in sensor:
            if value < 30 and value > 0:
                return True
        elif "OTH" in sensor:
            if value == 1:
                return True
        else:
            if value is not None:
                return True
        return False

    def check_alarm(self, sensorName, value) -> None:
        """
        Checks the alarm status of a specific sensor.

        Args:
        - sensorName (str): the name of the sensor.
        - value (float): the sensor's value.

        Returns:
        - None
        """
        if self.check_sensor(sensorName, value):
            if value < float(self.listSensorsConfig[sensorName]["lowAlarm"]) or value > float(self.listSensorsConfig[sensorName]["highAlarm"]):
                self.__sensorAlarmStatus[sensorName] = SensorAlarmStatus.ALARM
            elif value < float(self.listSensorsConfig[sensorName]["lowWarning"]) or value > float(self.listSensorsConfig[sensorName]["highWarning"]):
                self.__sensorAlarmStatus[sensorName] = SensorAlarmStatus.WARNING
            else:
                self.__sensorAlarmStatus[sensorName] = SensorAlarmStatus.SAFE
        else:
            self.__sensorAlarmStatus[sensorName] = SensorAlarmStatus.DAMMAGED

    def get_alarm_status(self, sensorName) -> dict:
        """
        Returns the alarm status of the specified sensor.

        Parameters:
            sensorName (str): Name of the sensor.

        Returns:
            dict: A dictionary containing the

        Args:
            sensorName (_type_):str

        Returns:
            dict: sensor alarm state
        """
        return self.__sensorAlarmStatus[sensorName]

    def get_all_alarm(self) -> dict:
        """
        Returns a dictionary of all the sensor alarm statuses.

        Returns:
            dict: sensors alarm statuses
        """
        return self.__sensorAlarmStatus
