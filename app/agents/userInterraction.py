# Author: Ala Rmida
import RPi.GPIO as GPIO
from time import sleep

class Sonor:
    def __init__(self):
        self.BUZZER_PIN = 22
        
        GPIO.setmode(GPIO.BCM)
        GPIO.setup(self.BUZZER_PIN, GPIO.OUT)
        GPIO.setwarnings(False)
    def CriticalSonor(self):
        for j in range(0, 10):
            GPIO.output(self.BUZZER_PIN, (j)%2)
            time.sleep(2)
    
    def CriticalAlarm(self):
        self.running_pump = True
        while self.running_pump :
            self.CriticalSonor()
            
    def fullTank(self):
        self.running_full_tank = True 
        while self.running_full_tank :
            GPIO.output(self.BUZZER_PIN, 1)
            time.sleep(1)
            GPIO.output(self.BUZZER_PIN, 0)
            time.sleep(1)
            
    def stopAlarmLiquid(self):
        self.running_full_tank = False
    def stopAlarmPump(self):
        self.running_pump = False
    

        