# Author: Ala Rmida

import math
import enum
from .constants import *
import socket

class Mode(enum.Enum):
    economic: 'economic'
    manual: 'manual'
    productive: 'productive'


class deviceCalibration:
    def get_absolute_humidity(temp, hum) -> float:
        '''
        Calculates the absolute humidity of air.

        @param temp: float, ambient temperature in Celsius.
        @param hum: float, ambient humidity in percentage.

        @return: float, absolute humidity in g/kg.
        '''
        tempK = temp + 273.15
        PVsat = 98100 * (10**(5.978-(2225/tempK)))
        PV = (hum/100) * PVsat
        HUMabs = 0.622 * (PV / (101325-PV))
        return HUMabs * 1000
    
    def get_temperature(absolute_humidity, relative_humidity) -> float:
        '''
            function to calculate air temperature
            @params :
                absolute_humidity : float , absolute humidity in g of moisture per kilogram of air
                relative_humidity : float , relative humidity between 0 and 100
            @return Temperature in degrees celcius
        '''	      
        HUMabs = absolute_humidity/1000
        PV = (HUMabs/0.622)*101325/(1+(HUMabs/0.622))
        Pvsat = 100*PV /relative_humidity
        tempK = 2225/(5.978-math.log10(Pvsat /98100))
        Temp = tempK - 273.15
        
        return Temp    

    def get_saturation_temperature(absolute_humidity):
        '''
        Calculates the saturation temperature of air.

        function to calculate air saturation temperature
        @params :
            absolute_humidity : number , absolute humidity in g of moisture per kilogram of air
        @return Temperature in degrees celcius
        '''
        return deviceCalibration.get_temperature(absolute_humidity, 100)
            

    def get_condensation_temperature():
        '''
        Calculates the condensation temperature of air.

        @raise NotImplementedError: this function is not implemented yet.
        '''
        raise NotImplementedError("get_condensation_temperature is not implemented yet")
        

    def calculate_expander_position():
        '''
        Calculates the expander position.

        @raise NotImplementedError: this function is not implemented yet.
        '''
        raise NotImplementedError("calculate_expander_position is not implemented yet")
    
def get_ip_address():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.connect(("8.8.8.8", 80))
    return s.getsockname()[0]



if __name__ == "__main__":
    print(deviceCalibration.get_saturation_temperature(6))
