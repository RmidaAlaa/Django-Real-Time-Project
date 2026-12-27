# Author: Ala Rmida
import serial
from .serializers import CreateSensorReadingsSerializer
from time import time, sleep
import logging
from random import randint
import glob
from .agents.alarm import AlarmHandler, SensorAlarmStatus
from .agents.deviceState import  AlarmSensor
logger = logging.getLogger()

#logging.basicConfig(filename="/home/pi/Desktop/userInterface/user/logs/sensors.log", format='%(asctime)s %(levelname)s: %(message)s', level=logging.WARNING)
class Sensors :
    def __init__(self, port=None) -> None:
        self.port = port
        self.currentReadings = {}
        self.savePeriod = 60
        self.__lastSave = 0
        self.__started = False
        self.alarmHandler = AlarmHandler()
        self.__AlarmSensor = AlarmSensor.isSAFE

        logger.info('Started sensors reading')
    
    def sendSerial(self, msg):
        if not self.__started :
            raise Exception("you must start the sensors communication first.")
        self.serialPort.write(msg.encode())
    
    def valid_sensor_reading(self, sensor):
        if self.currentReadings.get(sensor):
            return True
        return False

    def get_sensor_value(self,sensor):
        return self.currentReadings.get(sensor)


    def init(self) :
        try :
            self.port = glob.glob("/dev/ttyACM*")
            if len(self.port) == 0:
               self.port = glob.glob("/dev/ttyUSB*")[0]
            else :
                self.port = self.port[0]
        except Exception as e: 
            self.port = "COM3"
        try :
            self.serialPort = serial.Serial(
                port = self.port, baudrate = 9600
            )
            logger.info('Listening to port {} '.format(self.port))
            self.__started = True
            if self.__AlarmSensor == AlarmSensor.invalidSerialPort:
                self.__AlarmSensor = AlarmSensor.isSAFE
        except :
            logger.error("Failed to connectto port {}".format(self.port))
            self.__AlarmSensor = AlarmSensor.invalidSerialPort
            self.__started = False

    def get_sensor_status(self):
        return self.__AlarmSensor
    
    def saveReadings(self):
        data = self.currentReadings.copy()
        data.update(self.get_device_current_state())
        print(data)
        CreateSensorReadingsSerializer().create(data)
    
    def get_sensor_list(self, sensorList:list):
        to_return = {}
        for sensor in sensorList :
            to_return[sensor] = self.currentReadings.get(sensor)
        return to_return

    def reset_alarm(self):
        self.__AlarmSensor = AlarmSensor.SAFE

    def readings(self):
        while True :
            try :
                serialString = self.serialPort.readline()
                message = serialString.decode().rstrip()
                sensor, value = message.split(":")
                sensor = sensor.upper()
                
                if sensor not in ["LEVEL", "TT1", "HT1", "TT2", "WL", "OTH1", 'OTH2'] :
                    continue
                self.alarmHandler.check_alarm(sensor, float(value)) 
                #print(self.currentReadings)
                if sensor == "WL" :
                   # print(value)
                    if value == "nan" :
                        value = 0
                    elif float(value) < 0 :
                        value = 0
            
                self.currentReadings[sensor] = float(value)
                if time() - self.__lastSave > self.savePeriod :
                    self.__lastSave = time()
                    self.saveReadings()
                sleep(0.1)
            except Exception as e :
                sleep(2)
                self.init()
                self.__AlarmSensor = AlarmSensor.isRestarted
                logger.error('Error in sensors module: {} .'.format(str(e)))
                
                
                

    def close(self):
        del self.serialPort

