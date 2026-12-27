# Author: Ala Rmida

import pandas as pd 
from datetime import datetime, timedelta
import time
import sys
from app.models import SensorsReadings, job, CompressorJob
from app.serializers import SensorReadingsSerializer, JobSerializer, CompressorJobSerializer
class reportAgent :
    """
    A class for generating sensor readings report.
    """
    def syncronize_to_server(self):
        pass
    
    def get_sensor_value_by_date():
        """
        Generate a CSV file of sensor readings for the past 24 hours.

        Parameters:
            None

        Returns:
            str: The path of the generated CSV file.
        """
        date = datetime.today()
        start_date = datetime.today() - timedelta(days=1)
        readings = SensorsReadings.objects.filter(date__range=[start_date, date])
        data = {
            "date" : [],
            "TT1" : [],
            "TT2" : [],
            "HT1" : [],
            "LIQUID QUANTITY" : [],
            "MACHINE STATE WORKING" : [],
            "MODE" : [],
            "LIQUID LEVEL" : [],
            "COMPRESSOR WORKING" : [],
            "VALVE" : [],
            "MACHINE STATUS" : [],
            "ALARM STATUS" : [],
            "SENSORS ALARM" : []
        }
        for reading in readings:
            serialized_data = SensorReadingsSerializer(reading).data
            data["TT1"].append(serialized_data["TT1"])
            data["TT2"].append(serialized_data["TT2"])
            data["HT1"].append(serialized_data["HT1"])
            if serialized_data["WL"] :
                data["LIQUID QUANTITY"].append(serialized_data["WL"]*10)
            else :
                data["LIQUID QUANTITY"].append(serialized_data["WL"])
            data["date"].append(serialized_data["date"])
            data["MACHINE STATE WORKING"].append(serialized_data["WORKING"])
            data["MODE"].append(serialized_data["MODE"])
            data["LIQUID LEVEL"].append(serialized_data["LEVEL"])
            data["MACHINE STATUS"].append(serialized_data["STATUS"])
            data["ALARM STATUS"].append(serialized_data["ALARM"])
            data["SENSORS ALARM"].append(serialized_data["SENSORS"])
            if serialized_data["VALVE"] :
                data["VALVE"].append((round(serialized_data["VALVE"]*100)/15))
            else :
                data["VALVE"].append((serialized_data["VALVE"]))
            data["COMPRESSOR WORKING"].append(serialized_data["COMPRESSOR"])
        df = pd.DataFrame(data)
        print("saving to csv")
        df.to_csv('/home/pi/restapi/app/reports/{}.csv'.format(date.strftime("%m:%d:%Y %H:%M:%S")), index = False, encoding='utf-8')
        print("saved")
        return '/home/pi/restapi/app/reports/{}.csv'.format(date.strftime("%m:%d:%Y %H:%M:%S"))
        
    def get_all_sensor_readings_as_dataFrame():
        """
        Generate a CSV file of sensor readings for the all data.

        Parameters:
            None

        Returns:
            str: The path of the generated CSV file.
        """
        readings = SensorsReadings.objects.all()
        data = {
            "date" : [],
            "TT1" : [],
            "TT2" : [],
            "HT1" : [],
            "LIQUID QUANTITY" : [],
            "MACHINE STATE WORKING" : [],
            "MODE" : [],
            "LIQUID LEVEL" : [],
            "COMPRESSOR WORKING" : [],
            "VALVE" : [],
            "ALARM STATUS" : [],
            "SENSORS ALARM" : []
        }
        for reading in readings:
            serialized_data = SensorReadingsSerializer(reading).data
            data["TT1"].append(serialized_data["TT1"])
            data["TT2"].append(serialized_data["TT2"])
            data["HT1"].append(serialized_data["HT1"])
            data["VALVE"].append(serialized_data["VALVE"])
            if serialized_data["WL"] :
                data["LIQUID QUANTITY"].append(serialized_data["WL"]*10)
            else :
                data["LIQUID QUANTITY"].append(serialized_data["WL"])
            data["date"].append(serialized_data["date"])
            data["MACHINE STATE WORKING"].append(serialized_data["WORKING"])
            data["MODE"].append(serialized_data["MODE"])
            data["LIQUID LEVEL"].append(serialized_data["LEVEL"])
            data["COMPRESSOR WORKING"].append(serialized_data["COMPRESSOR"])
            data["ALARM STATUS"].append(serialized_data["ALARM"])
            data["SENSORS ALARM"].append(serialized_data["SENSORS"])
        date = datetime.today()
        df = pd.DataFrame(data)
        print("saving to csv")
        file_name = '/home/pi/restapi/app/reports/all_data{}.csv'.format(date.strftime("%m:%d:%Y %H:%M:%S"))
        df.to_csv(file_name, index = False, encoding='utf-8')
        return file_name
        
        
        
if __name__ == "__main__":
    reportAgent.get_all_sensor_readings_as_dataFrame()
     


