# Author: Ala Rmida



class command :
    def __init__(self, pins: dict)-> None :
        self.fanPin = pins.get("fan")
        self.compressorPin = pins.get("compressor")
        self.pumpPin = pins.get("pump")
        