# Author: Ala Rmida
import json
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from channels.generic.websocket import WebsocketConsumer
from time import sleep
import logging
from threading import Thread
from django.db.models.signals import pre_save
from django.dispatch import receiver
from .agents.deviceManager import DeviceManager
from .serializers import deviceSerializer
from app.agents.reportAgent import reportAgent
from .models import Device
POWER_EVENTS = {
    "power": "o",
    "fan": "f",
    "prompt": "p",
    "compressor": "c",
    "expander" : "x"
}

d = DeviceManager()
process = Thread(target=d.OnDuty)
process.start()
class ScreenConsumer(WebsocketConsumer):
    def connect(self):  
        self.accept()
        self.running = True
        self.send(text_data=json.dumps({
                            'message': d.device.get_device_status(),
                            'event': "device_status",
                            "type": "status_message",
                            }, default=str))

    def disconnect(self, close_code):
        self.running = False

    

    def receive(self, text_data):
        text_data_json = json.loads(text_data)
        print(text_data_json)
        event = text_data_json.get("event")
        messageType = text_data_json.get("type")
        message = text_data_json.get("message")
        if messageType == "commandBoard":
            if not d.has_major_alarm() :
                if message:
                        # self.sonor.start_device()
                    try:
                        #print(POWER_EVENTS[event])
                        if event == "prompt" :
                            if d.is_recycling_duty :
                                self.send(text_data=json.dumps({
                                'message': {"event": event,
                                            "status": "Error",
                                            "value": message},
                                'event': "device_power",
                                "type": "status_message"
                                }, default=str))
                            else :
                                d.manual_pump = True
                                d.start_liquid_service()
                                self.send(text_data=json.dumps({
                                        'message': {"event": event,
                                                    "status": "Success",
                                                    "value": message},
                                        'event': "device_power",
                                        "type": "status_message",

                                        }, default=str))
                        else :
                            d.start_machine()
                            d.change_status(True)
                            self.send(text_data=json.dumps({
                                    'message': {"event": event,
                                                "status": "Success",
                                                "value": message},
                                    'event': "device_power",
                                    "type": "status_message",

                                    }, default=str)) 
                    except Exception as e:
                        d.sensors.init()
                        self.send(text_data=json.dumps({
                                'message': {"event": event,
                                            "status": "Error",
                                            "value": message},
                                'event': "device_power",
                                "type": "status_message"
                                }, default=str))
                        return
                else:
                    #print(POWER_EVENTS[event])
                    # self.sonor.stop_device()
                    try:
                        if event == "prompt" :
                            if d.is_recycling_duty :
                                self.send(text_data=json.dumps({
                                'message': {"event": event,
                                            "status": "Error",
                                            "value": message},
                                'event': "device_power",
                                "type": "status_message"
                                }, default=str))
                            else :
                                
                                d.stop_liquid_service()
                                d.manual_pump = False
                                self.send(text_data=json.dumps({
                                        'message': {"event": event,
                                                    "status": "Success",
                                                    "value": message},
                                        'event': "device_power",
                                        "type": "status_message",

                                        }, default=str))
                        else :
                        
                            #print(POWER_EVENTS[event])
                            d.stop_machine()
                            d.change_status(False)
                            self.send(text_data=json.dumps({
                                    'message': {"event": event,
                                                "status": "Success",
                                                "value": message},
                                    'event': "device_power",
                                    "type": "status_message",
                                    }, default=str))
                            
                    except Exception as e:
                        print(e)
                        d.sensors.init()
                        self.send(text_data=json.dumps({
                                'message': {"event": event,
                                            "status": "Error",
                                            "value": message},
                                'event': "device_power",
                                "type": "status_message"
                                }, default=str))
                        return
                
            
                
            else : 
                print("error major alarm detetcted")
                self.send(text_data=json.dumps({
                                'message': {"event": event,
                                            "status": "Error",
                                            "value": message, 
                                            "reason": d.get_alarm_status()},
                                'event': "device_power",
                                "type": "status_message"
                                }, default=str))
        else :
            self.send(text_data=json.dumps(text_data_json))
    def get_device_status(self,event):
        print(event)

    def commandBoard(self, event):
        print(event)

class sensorCosumer(WebsocketConsumer):
    def connect(self):  
        self.accept()
        self.running = True
        sensorThread = Thread(target=self.event_handler)
        sensorThread.start()

    def disconnect(self, close_code):
        self.running = False
    def event_handler(self):
        last_reading = {}
        while self.running :
            try :
                readings = d.sensors.get_sensor_list(["TT1", "HT1", "WL"])

                to_send = {}
                for sensor in readings :
                    if readings[sensor] is None:
                        if sensor not in last_reading.keys() :
                            to_send[sensor] = readings[sensor]
                        elif readings[sensor] != last_reading.get(sensor):
                            to_send[sensor] = readings[sensor]
                    else :
                        readings[sensor] = round(float(readings[sensor]),1)
                        if readings[sensor] != last_reading.get(sensor):
                            to_send[sensor] = readings[sensor]
                            last_reading[sensor] = readings[sensor]
                for sensor in to_send.keys():
                    if  to_send[sensor] == "WL" and to_send[sensor] is not None :
                        to_send[sensor] = to_send[sensor]
                    self.send(text_data=json.dumps({
                        'message' : to_send[sensor],
                        'event'   : sensor
                    }))
                    sleep(1)
                #print(to_send)
                sleep(1)
                    
            except Exception as e :
                print(e)
            sleep(1)


class alarmCosumer(WebsocketConsumer):
    def connect(self):  
        self.accept()
        self.send(text_data=json.dumps({
                                        'message': {"alarmMachine": d.get_alarm_status(),
                                                    "alarmSensor": d.get_sensor_alarm_status()},
                                        'event': "alarm_status",
                                        "type": "status_message",
                                        }, default=str))

    def disconnect(self, close_code):
        self.running = False
    
    def receive(self, text_data):
        text_data_json = json.loads(text_data)
        print(text_data_json)
        event = text_data_json.get("event")
        messageType = text_data_json.get("type")
        message = text_data_json.get("message")
        if event == "resetAlarm" :
            d.reset_alarm_status()
    