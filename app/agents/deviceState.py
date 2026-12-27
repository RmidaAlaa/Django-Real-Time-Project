# Author: Ala Rmida
from enum import Enum

# TODO fix this sh!t

class Status(Enum):
    """
    Enumeration of device statuses.

    Attributes:
        isRunning (str): Device is running.
        isTankFull (str): Device has reached full liquid level.
        isAlarm (str): Device is in alarm state.
        isCritical (str): Device is in critical state.
        isOnPumpDuty (str): Device is on pump duty.
        isOnDefrostDuty (str): Device is on defrost duty.
        isDiagnostic (str): Device is in diagnostic mode.
        isUnConfigured (str): Device is unconfigured.
        isReadyToWork (str): Device is ready to work.
        isInitializing (str): Device is initializing.
        isStopped (str): Device is stopped.
    """
    isRunning = "Running"
    isTankFull = "Tank Full"
    isAlarm = "Alarm "
    isCritical = "Critical"
    isOnPumpDuty = "Pump Duty"
    isOnDefrostDuty = "Defrost Duty" 
    isDiagnostic = "Diagnostic"
    isUnConfigured = "UnConfigured"
    isReadyToWork = "Ready To Work"
    isInitializing = "Initializing"
    isStopped = "Stopped"
    
class AlarmSensor(Enum):
    """
    Enumeration of alarm sensors.

    Attributes:
        DHT (str): DHT sensor.
        AKS (str): AKS sensor.
        LIQUID_LEVEL (str): Liquid level sensor.
        LIQUID_PRESSURE (str): Liquid pressure sensor.
        isSAFE (str): Device is safe.
        invalidSerialPort (str): Invalid serial port.
        inValidOTH (str): Invalid OTH.
    """
    DHT ="DHT"
    AKS = "AKS"
    LIQUID_LEVEL = "Liquid Level"
    LIQUID_PRESSURE = "Liquid Pressure"
    isSAFE = "SAFE"
    invalidSerialPort = "Invalid Serial Port"
    inValidOTH = "Invalid OTH"
    isRestarted = "Restarted"
class AlarmStatus(Enum):
    """
    Enumeration of alarm statuses.

    Attributes:
        damagedSensor (str): Damaged sensor.
        isFrost (str): Device is in frost state.
        invalidSerialPort (str): Invalid serial port.
        inValidPump (str): Invalid pump.
        isSAFE (str): Device is safe.
        damagedFilter (str): Damaged filter.
    """
    damagedSensor ="Damaged Sensor"
    isFrost = "Frost"
    invalidSerialPort = "Invalid Serial Port"
    inValidPump = "Invalid Pump"
    isSAFE = "SAFE"
    damagedFilter = "Damaged Filter"
    
    