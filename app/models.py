# Author: Ala Rmida
from django.db import models
from django.utils import timezone
from datetime import datetime
from .signals import changed_device_signal
import time


class Filter(models.Model):
    """
    A model representing a filter.

    Fields:
    - last_changed (DateTimeField): The datetime when the filter was last changed. Default is the current timezone.
    - status (CharField): The status of the filter. Max length is 20 characters. Default is "safe".
    - reliability (IntegerField): The reliability of the filter. Default is 10000.
    - working (IntegerField): The number of working filters. Default is 0.
    """
    last_changed = models.DateTimeField(default=timezone.now)
    status = models.CharField(max_length=20, default="safe")
    reliability = models.IntegerField(default=10000)
    working = models.IntegerField(default=0)


class ResineFilter(Filter):
    """
    A model representing a resin filter.

    Inherits from:
    - Filter (models.Model): The base filter model.

    Methods:
    - check_filter(): Checks if the filter is working properly.
    - get_filter_status(): Returns the current status of the filter.
    - change_filter(): Changes the filter and resets its working count.
    """

    def check_filter(self):
        """
        Checks if the filter is working properly.

        Returns:
        - True if the working count is less than or equal to the reliability, else False.
        """
        if self.working > self.reliability:
            return False
        return True

    def get_filter_status(self):
        """
        Returns the current status of the filter.

        Returns:
        - "critical" if the working count is greater than the reliability, 
          "warning" if the working count is between reliability-1000 and reliability, 
          else "safe".
        """
        if self.working > self.reliability:
            return "critical"
        elif self.reliability - 1000 < self.working <= self.reliability:
            return "warning"
        else:
            return "safe"

    def change_filter(self):
        """
        Changes the filter and resets its working count.

        Updates:
        - last_changed: The current datetime.
        - working: 0.

        Returns:
        - None.
        """
        self.last_changed = timezone.now()
        self.working = 0
        self.save()


class AirFilter(Filter):
    """
    A model representing an air filter.

    Inherits from:
    - Filter (models.Model): The base filter model.

    Methods:
    - check_filter(): Checks if the filter is working properly.
    - get_filter_status(): Returns the current status of the filter.
    - chcd ange_filter(): Changes the filter and resets its working count.
    """
    def check_filter(self) -> bool:
        """
        Checks if the filter is working properly.

        Returns:
        - True if the time elapsed since the last change is less than the filter's reliability,
          else False.
        """
        elapsed_time_hours = (timezone.now() - self.last_changed).total_seconds() / 3600
        if elapsed_time_hours > self.reliability:
            return False
        return True

    def get_filter_status(self) -> str:
        """
        Returns the current status of the filter.

        Returns:
        - "critical" if the filter's working time in minutes is greater than the reliability,
          "warning" if the time elapsed since the last change in minutes is between reliability-1000
          and reliability, else "safe".
        """
        elapsed_time_minutes = (timezone.now() - self.last_changed).total_seconds() / 60
        if elapsed_time_minutes / self.working > self.reliability:
            return "critical"
        elif elapsed_time_minutes > (self.reliability - 1000):
            return "warning"
        else:
            return "safe"

    def change_filter(self) -> None:
        """
        Changes the filter and resets its working count.

        Updates:
        - last_changed: The current datetime.
        - working: 0.

        Returns:
        - None.
        """
        self.last_changed = timezone.now()
        self.working = 0
        self.save()

class ParticuleFilter(Filter):
    """
    A model representing a particulate filter.

    Inherits from:
    - Filter (models.Model): The base filter model.

    Methods:
    - check_filter(): Checks if the filter is working properly.
    - get_filter_status(): Returns the current status of the filter.
    - change_filter(): Changes the filter and resets its working count.
    """
    def check_filter(self) -> bool:
        """
        Checks if the filter is working properly.

        Returns:
        - True if the working time is less than the filter's reliability, else False.
        """
        if self.working > self.reliability:
            return False
        return True

    def get_filter_status(self) -> str:
        """
        Returns the current status of the filter.

        Returns:
        - "critical" if the working time is greater than the reliability,
          "warning" if the working time is between reliability-1000 and reliability,
          else "safe".
        """
        if self.working > self.reliability:
            return "critical"
        elif self.working > self.reliability - 1000:
            return "warning"
        else:
            return "safe"

    def change_filter(self) -> None:
        """
        Changes the filter and resets its working count.

        Updates:
        - last_changed: The current datetime.
        - working: 0.

        Returns:
        - None.
        """
        self.last_changed = timezone.now()
        self.working = 0
        self.save()

class UvFilter(Filter):
    """
    A model representing a UV filter.

    Inherits from:
    - Filter (models.Model): The base filter model.

    Methods:
    - check_filter(): Checks if the filter is working properly.
    - get_filter_status(): Returns the current status of the filter.
    - change_filter(): Changes the filter and resets its working count.
    """
    def check_filter(self) -> bool:
        """
        Checks if the filter is working properly.

        Returns:
        - True if the working time is less than the filter's reliability, else False.
        """
        if (self.working / 60) > self.reliability:
            return False
        return True

    def get_filter_status(self) -> str:
        """
        Returns the current status of the filter.

        Returns:
        - "critical" if the working time is greater than the reliability,
          "warning" if the working time is between reliability-1000 and reliability,
          else "safe".
        """
        if (self.working / 60) > self.reliability:
            return "critical"
        elif (self.working / 60) > (self.reliability - 1000):
            return "warning"
        else:
            return "safe"

    def change_filter(self) -> None:
        """
        Changes the filter and resets its working count.

        Updates:
        - last_changed: The current datetime.
        - working: 0.

        Returns:
        - None.
        """
        self.last_changed = timezone.now()
        self.working = 0
        self.save()

class Mineralizer(Filter):
    """
    A Django model representing a mineralizer filter.
    Inherits from the `filter` model.

    Fields:
    last_changed (DateTimeField): The date and time the filter was last changed.
    status (CharField): The current status of the filter ('safe', 'warning', or 'critical').
    reliability (IntegerField): The maximum number of working minutes the filter can operate before needing to be changed.
    working (IntegerField): The number of working minutes the filter has operated since its last change.
    """

    def check_filter(self):
        """
        Check if the filter is still working within its reliability limit.
        :return: True if the filter is still working, False otherwise.
        """
        if self.working > self.reliability:
            return False
        return True

    def get_filter_status(self):
        """
        Get the current status of the filter based on its working time and reliability limit.
        :return: The filter status as a string ('safe', 'warning', or 'critical').
        """
        if self.working > self.reliability:
            return "critical"
        elif self.working > (self.reliability - 1000):
            return "warning"
        else:
            return "safe"

    def change_filter(self):
        """
        Reset the working time of the filter and update the last_changed field to the current date and time.
        """
        self.last_changed = timezone.now()
        self.working = 0
        self.save()

class Expander(models.Model):
    """
    Model representing an expander with a current position.

    Attributes:
    -----------
    current_position : int
        Current position of the expander, default is 15.

    Methods:
    --------
    change_position(new_position: int)
        Updates the current position of the expander to the new position provided and saves it to the database.
    """
    current_position = models.IntegerField(default=15)

    def change_position(self, new_position: int) -> None:
        """
        Updates the current position of the expander to the new position provided and saves it to the database.

        Parameters:
        -----------
        new_position : int
            The new position to set for the expander.

        Returns:
        --------
        None
        """
        self.current_position = new_position
        self.save()


class Device(models.Model):
    """
    A model representing a device.

    Fields:
        deviceId (CharField): The ID of the device. Max length is 20 characters. Default is an empty string.
        location (CharField): The location of the device. Max length is 20 characters. Can be null.
        status (BooleanField): The current status of the device. Default is False.
        fan (BooleanField): The current status of the fan. Default is False.
        compressor (BooleanField): The current status of the compressor. Default is False.
        pump (BooleanField): The current status of the pump. Default is False.
        power (BooleanField): The current status of the power. Default is False.
        uv (BooleanField): The current status of the ultraviolet filter. Default is False.
        is_active (BooleanField): Whether the device is active or not. Default is True.
        autoDefrost (BooleanField): Whether the device has an automatic defrost system. Default is True.
        mode (CharField): The mode of the device. Max length is 30 characters. Default is "economic".
                           Choices are "economic", "productive", and "manual".
        connected (BooleanField): Whether the device is currently connected or not. Default is False.
        deviceType (CharField): The type of the device. Max length is 50 characters.
        isBle (BooleanField): Whether the device uses Bluetooth Low Energy. Default is True.
        isLte (BooleanField): Whether the device uses Long-Term Evolution. Default is True.
        isWifi (BooleanField): Whether the device uses Wi-Fi. Default is True.
        logTime (FloatField): The time interval for logging device data in seconds. Default is 900 (15 minutes).
    """
    deviceId = models.CharField(max_length=20, default="")
    location = models.CharField(max_length=20, null=True)
    status = models.BooleanField(default=False)
    fan = models.BooleanField(default=False)
    compressor = models.BooleanField(default=False)
    pump = models.BooleanField(default=False)
    power = models.BooleanField(default=False)
    uv = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    autoDefrost = models.BooleanField(default=True)
    mode = models.CharField(default="economic", max_length=30)
    connected = models.BooleanField(default=False)
    deviceType = models.CharField(max_length=50)
    isBle = models.BooleanField(default=True)
    isLte = models.BooleanField(default=True)
    isWifi = models.BooleanField(default=True)
    logTime = models.FloatField(default=900)

    def change_mode(self, mode):
        """
        Changes the mode of the device. Valid options are "economic", "productive", or "manual".

        Args:
        - mode (str): The mode to set the device to.

        Returns:
        - None
        """
        assert mode in ("economic", "productive", "manual"), 'mode Must be a choice of "economic", "productive", "manual"'
        self.mode = mode
        self.save()
        # Send signal to notify other classes of a change in status
        changed_device_signal.send(sender=self.__class__)

    def start_compressor(self):
        """
        Turns on the compressor of the device.

        Returns:
        - None
        """
        self.compressor = True
        self.save()
        # Send signal to notify other classes of a change in status
        changed_device_signal.send(sender=self.__class__)

    def start_fan(self):
        """
        Turns on the fan of the device.

        Returns:
        - None
        """
        self.fan = True
        self.save()
        # Send signal to notify other classes of a change in status
        changed_device_signal.send(sender=self.__class__)

    def start_uv(self):
        """
        Turns on the UV component of the device.

        Returns:
        - None
        """
        self.uv = True
        self.save()
        # Send signal to notify other classes of a change in status
        changed_device_signal.send(sender=self.__class__)

    def start_pump(self):
        """
        Turns on the pump of the device.

        Returns:
        - None
        """
        self.pump = True
        self.save()
        # Send signal to notify other classes of a change in status
        changed_device_signal.send(sender=self.__class__)

    def start_device(self) -> None:
        """
        Starts the device by turning on the fan, compressor, and power attributes.
        Saves the changes to the database and sends a signal to notify other classes of the status change.
        """
        self.fan = True
        self.compressor = True
        self.power = True
        self.save()
        print("start_device")
        changed_device_signal.send(sender=self.__class__)

    def stop_compressor(self) -> None:
        """
        Stops the compressor by setting the compressor attribute to False.
        Saves the changes to the database and sends a signal to notify other classes of the status change.
        """
        self.compressor = False
        self.save()
        changed_device_signal.send(sender=self.__class__)

    def stop_fan(self) -> None:
        """
        Stops the fan by setting the fan attribute to False.
        Saves the changes to the database and sends a signal to notify other classes of the status change.
        """
        self.fan = False
        self.save()
        changed_device_signal.send(sender=self.__class__)

    def stop_uv(self) -> None:
        """
        Stops the UV by setting the uv attribute to False.
        Saves the changes to the database and sends a signal to notify other classes of the status change.
        """
        self.uv = False
        self.save()
        changed_device_signal.send(sender=self.__class__)

    def stop_pump(self) -> None:
        """
        Stops the pump by setting the pump attribute to False.
        Saves the changes to the database and sends a signal to notify other classes of the status change.
        """
        self.pump = False
        self.save()
        changed_device_signal.send(sender=self.__class__)

    def stop_device(self) -> None:
        """
        Stops the device by turning off the fan, compressor, and power attributes.
        Saves the changes to the database and sends a signal to notify other classes of the status change.
        """
        self.fan = False
        self.compressor = False
        self.power = False
        self.save()
        changed_device_signal.send(sender=self.__class__)

    def block_device(self) -> None:
        """
        Blocks the device by setting the is_active attribute to False.
        Saves the changes to the database and sends a signal to notify other classes of the status change.
        """
        self.is_active = False
        self.save()
        changed_device_signal.send(sender=self.__class__)

    def unblock_device(self) -> None:
        """
        Unblocks the device by setting the is_active attribute to True.
        Saves the changes to the database and sends a signal to notify other classes of the status change.
        """
        self.is_active = True
        self.save()
        changed_device_signal.send(sender=self.__class__)

    def get_device_status(self):
        """
        Get the status of the device.

        Returns:
            dict: A dictionary containing the status of the device, including device ID,
                whether the device is active, the status of the fan, compressor, pump, power,
                status, connectivity, and mode.
        """
        return {
            "deviceID": self.deviceId,
            "is_active":  self.is_active,
            "fan": self.fan,
            "compressor": self.compressor,
            "pump": self.pump,
            "power": self.power,
            "status": self.status,
            "connected": self.connected,
            "mode": self.mode
        }

    def init_device(self, **kwargs):
        """
        Initialize the device with the provided parameters.

        Args:
            **kwargs: A dictionary containing the initialization parameters for the device,
                    including device ID, device type, Bluetooth Low Energy (BLE) status,
                    WiFi status, and Long-Term Evolution (LTE) status.
        Raises:
            AssertionError: If the device is already initialized.
        """
        assert len(self.deviceId) == 0, "device already inited"
        self.deviceId = kwargs.get("id")
        self.deviceType = kwargs.get("deviceType")
        self.isBle = kwargs.get("ble")
        self.isWifi = kwargs.get("wifi")
        self.isLte = kwargs.get("lte")
        self.save()
        changed_device_signal.send(sender=self.__class__)

    def is_inited(self):
        """
        Check if the device is initialized.

        Returns:
            bool: True if the device is initialized, False otherwise.
        """
        if len(self.deviceId):
            return True
        return False

class job(models.Model):
    """
    A class representing a job in a system.

    Attributes:
        start_time (float): The start time of the job, in seconds since the epoch.
        end_time (float): The end time of the job, in seconds since the epoch.
        mode (str): The mode of the job, e.g. "normal" or "turbo".
        temperature (float): The temperature at which the job is running, in degrees Celsius.
        humidity (float): The humidity at which the job is running, as a percentage.
        working_minutes (float): The duration of the job, in minutes.

    Methods:
        end_job(end_time=None): Ends the job and calculates the duration.
    """
    start_time = models.FloatField(default=time.time())
    end_time = models.FloatField(null=True)
    mode = models.CharField(max_length=30, default="normal")
    temperature = models.FloatField(null=True)
    humidity = models.FloatField(null=True)
    working_minutes = models.FloatField(null=True)

    def end_job(self, end_time=None):
        """
        Sets the end time of the job, calculates the working minutes,
        and saves the job instance.

        Args:
            end_time (float, optional): The time when the job ended. Defaults to None.
        Raises:
            AssertionError: If the calculated working minutes is less than 0.
        """
        if end_time == None:
            self.end_time = time.time()
        else:
            self.end_time = end_time
        self.working_minutes = (self.end_time - self.start_time) / 60
        assert self.working_minutes >= 0, "End time or start time is wrong"
        self.save()


class CompressorJob(models.Model):
    """
    A model representing a compressor job, which is a job that involves the operation of a compressor.

    Fields:
    working (bool): A boolean indicating whether the compressor is currently working.
    start_time (float): A Unix timestamp indicating the time when the compressor job started.
    end_time (float): A Unix timestamp indicating the time when the compressor job ended.
    minutes (float): The number of minutes the compressor worked during the job.
    job (ForeignKey to job): A foreign key to the job associated with this compressor job.
    """
    working = models.BooleanField(default=True)
    start_time = models.FloatField(default=time.time())
    end_time = models.FloatField(null=True)
    minutes = models.FloatField(null=True)
    job = models.ForeignKey(job, on_delete=models.DO_NOTHING)

    def end_job(self, end_time=None):
        """
        End the compressor job and calculate the number of minutes it ran.

        Args:
        end_time (float, optional): A Unix timestamp indicating the time when the compressor job ended. If not
            provided, the current time will be used.

        Raises:
        AssertionError: If the calculated number of minutes is negative.

        Returns:
        None
        """
        if end_time == None:
            self.end_time = time.time()
        else:
            self.end_time = end_time
        self.minutes = (self.end_time - self.start_time) / 60
        assert self.minutes > 0, "End time or start time is wrong"
        self.save()

class SensorsReadings(models.Model):
    """
    A model that represents the readings from various sensors.

    Fields:
    - date (DateTimeField): The date and time the readings were taken.
    - TT1 (FloatField): Air temperature upstream system (in Celsius).
    - TT2 (FloatField): Air temperature after the cooling stage (in Celsius).
    - HT1 (FloatField): Air humidity upstream system (in percentage).
    - WL (FloatField): Liquid quantity in liters.
    - VALVE (IntegerField): The valve used for the readings.
    - WORKING (BooleanField): Whether the system is working or not.
    - COMPRESSOR (BooleanField): Whether the compressor is on or not.
    - MODE (CharField): The current mode of the system.
    - LEVEL (FloatField): The liquid level in the system.
    - STATUS (CharField): The current status of the system.
    - SENSORS (CharField): The status of the sensors.
    - ALARM (CharField): The status of the alarm.
    """
    date = models.DateTimeField(auto_now=True)
    TT1 = models.FloatField(
        verbose_name="Air temperature upstream system (in Celsius)",
        null=True
    )
    TT2 = models.FloatField(
        verbose_name="Air temperature after the cooling stage (in Celsius)",
        null=True
    )
    HT1 = models.FloatField(
        verbose_name="Air humidity upstream system (in percentage)",
        null=True
    )
    WL = models.FloatField(
        verbose_name="Liquid quantity in liters",
        null=True
    )
    VALVE = models.IntegerField(
        verbose_name="Valve used for the readings",
        default=15,
        null=True
    )
    WORKING = models.BooleanField(
        verbose_name="Whether the system is working or not",
        default=True,
        null=True
    )
    COMPRESSOR = models.BooleanField(
        verbose_name="Whether the compressor is on or not",
        default=True,
        null=True
    )
    MODE = models.CharField(
        verbose_name="Current mode of the system",
        max_length=15,
        default="normal",
        null=True
    )
    LEVEL = models.FloatField(
        verbose_name="Liquid level in the system",
        null=True
    )
    STATUS = models.CharField(
        verbose_name="Current status of the system",
        max_length=20,
        default="Running"
    )
    SENSORS = models.CharField(
        verbose_name="Status of the sensors",
        max_length=20,
        default="SAFE"
    )
    ALARM = models.CharField(
        verbose_name="Status of the alarm",
        max_length=20,
        default="SAFE"
    )

class Sensor(models.Model):
    """
    A sensor model for monitoring and managing sensor data.

    Fields:
    - name: CharField with max length of 30 characters, unique.
    - lowWarning: FloatField, default is 0.
    - lowAlarm: FloatField, default is 0.
    - highWarning: FloatField, default is 100.
    - highAlarm: FloatField, default is 100.

    Utilities:
    - get_alarm(): Returns a dictionary of all alarm values.
    - update_setup(data): Updates the sensor's alarm values and saves the changes.
    - is_valid_setup(): Checks if the sensor's alarm values are valid and raises an error if not.
    """

    name = models.CharField(max_length=30, unique=True)
    lowWarning = models.FloatField(default=0)
    lowAlarm = models.FloatField(default=0)
    highWarning = models.FloatField(default=100)
    highAlarm = models.FloatField(default=100)

    def get_alarm(self):
        """
        Returns a dictionary of all alarm values.

        Returns:
        - Dictionary with keys "lowWarning", "lowAlarm", "highWarning", and "highAlarm".
        """
        return {
            "lowWarning": self.lowWarning,
            "lowAlarm": self.lowAlarm,
            "highWarning": self.highWarning,
            "highAlarm": self.highAlarm
        }

    def update_setup(self, data):
        """
        Updates the sensor's alarm values and saves the changes.

        Args:
        - data: Dictionary with keys "lowWarning", "lowAlarm", "highWarning", and "highAlarm".
        """
        self.lowWarning = data.get("lowWarning")
        self.lowAlarm = data.get("lowAlarm")
        self.highWarning = data.get("highWarning")
        self.highAlarm = data.get("highAlarm")
        self.is_valid_setup()
        self.save()

    def is_valid_setup(self):
        """
        Checks if the sensor's alarm values are valid and raises an error if not.
        """
        if float(self.lowAlarm) > float(self.highAlarm):
            raise ValueError("low alarm value must be < high alarm")
        if float(self.lowAlarm) > float(self.lowWarning):
            raise ValueError("low alarm value must be < low warning")
        if float(self.highAlarm) < float(self.highWarning):
            raise ValueError("high alarm value must be > high warning")

class SensorsLog(models.Model):
    """
    Represents a log of sensor readings.

    Fields:
    - date: The date and time of the reading.
    - configuration: The sensor configuration associated with the reading.
    - description: A description of the reading.
    - value: The value of the reading.
    """
    date = models.DateTimeField(
        auto_now=True,
        help_text="The date and time of the reading."
    )
    configuration = models.ForeignKey(
        to=Sensor,
        on_delete=models.DO_NOTHING,
        help_text="The sensor configuration associated with the reading."
    )
    description = models.CharField(
        max_length=200,
        help_text="A description of the reading."
    )
    value = models.FloatField(
        help_text="The value of the reading."
    )


class DeviceLog(models.Model):
    """
    A class representing the log of device readings.

    Fields:
    - date (DateTimeField): the date and time of the log entry.
    - job (CharField): a string representing the job performed by the device.
    - humidity (FloatField): the humidity reading taken by the device, in percentage (null=True).
    - temperature (FloatField): the temperature reading taken by the device, in Celsius degrees (null=True).
    - liquidLevel (FloatField): the liquid level reading taken by the device, in liters (null=True).
    """
    date = models.DateTimeField(auto_now=True)
    job = models.CharField(max_length=100)
    humidity = models.FloatField(null=True)
    temperature = models.FloatField(null=True)
    liquidLevel = models.FloatField(null=True)
class productionTotal(models.Model):
    """
    A model for tracking the amount of volume produced.

    Fields:
        totalProduced (float): The total amount of volume produced.
        
    Methods:
        count(liquid: float) -> None:
            Increases the total volume produced by the given amount.
    """

    totalProduced = models.FloatField(default=0)

    def count(self, liquid: float) -> None:
        """
        Increases the total volume produced by the given amount.

        Args:
            liquid (float): The amount of liquid to add to the total generated.

        Returns:
            None.
        """
        self.totalProduced += liquid
        self.save()
