# Author: Ala Rmida
import websocket
import _thread as thread
import time
import threading
import json
from ..models import SensorsReadings, Device, Expander
from ..serializers import SensorReadingsSerializer
# from .userInterraction import Sonor

POWER_EVENTS = {
    "power": "o",
    "fan": "f",
    "prompt": "p",
    "compressor": "c",
    "expander" : "x"
}

class WebSocketClient:
    """
    A WebSocket client class to establish and maintain a connection with the server.

    Attributes:
    -----------
    server_url : str
        The URL of the server to connect to.
    logger : object
        The object to handle logging.
    ws : object
        The WebSocketApp object.
    __connected : bool
        Indicates whether the client is connected to the server or not.
    
    Methods:
    --------
    connect():
        Connects the client to the server.
    send_message(msg: dict):
        Sends a message to the server.
    on_error(ws, error):
        Handles the error occurred during the communication with the server.
    on_close(ws, close_status_code, close_msg):
        Handles the closing of the connection with the server.
    send_from(message):
        Sends a message to the server.
    get_status():
        Returns the status of the connection.
    start():
        Starts the connection to the server and keeps the connection alive.
    """
    def __init__(self, logger,server_url="ws://cloud.example.com/ws/device_21/device/"):
        """
        Initializes the WebSocketClient instance.

        Parameters:
        -----------
        logger : object
            The object to handle logging.
        server_url : str, optional
            The URL of the server to connect to, by default "ws://cloud.example.com/ws/device_21/device/".
        """
        self.server_url = server_url
        self.logger = logger
        

    def connect(self):
        """
        Connects the client to the server.
        raises : 
            None
        returns :
            None
        """
        try:
            self.ws = websocket.WebSocketApp(self.server_url,
                                             on_message=self.on_message,
                                             on_error=self.on_error,
                                             on_close=self.on_close)
            self.__connected = True
            self.logger.debug("connected to server adress : " + self.server_url)
        except Exception as e:
            self.logger.error("error connecting to server adress : " + self.server_url + "error : " + str(e))

    def send_message(self, msg: dict):
        """
        Sends a message to the server.

        Parameters:
        -----------
        msg : dict
            The message to be sent to the server.
        Raises : 
            None
        Returns :
            None
        """
        self.ws.send(json.dumps(msg))

    

    def on_error(self, ws, error):
        """
        Handles the error occurred during the communication with the server.

        Parameters:
        -----------
        ws : object
            The WebSocketApp object.
        error : object
            The error object containing details of the error.
        Raises : 
            None
        Returns :
            None
        """
        print(error)

    def on_close(self, ws, close_status_code, close_msg):
        """
        Handles the closing of the connection with the server.

        Parameters:
        -----------
        ws : object
            The WebSocketApp object.
        close_status_code : int
            The status code representing the reason for the connection closure.
        close_msg : str
            The message associated with the connection closure.
        Raises : 
            None
        Returns :
            None
        """
        self.logger.info("### Connection  closed closed ###")

    def send_from(self, message):
        """
        Sends a message to the server.

        Parameters:
        -----------
        message : object
            The message to be sent to the server.
        Raises : 
            None
        Returns :
            None
        """
        self.ws.send(json.dumps(message))

    def get_status(self):
        """
        Returns the status of the connection.

        Returns:
        --------
        bool
            True, if the client is connected to the server; False, otherwise.
        """
        return self.ws.connected
    
    def start(self):
        """
        Starts the connection to the server and keeps the connection alive.
        """
        while True:
            self.ws.on_open = self.on_open
            self.ws.run_forever()
            self.handle_connection_status(False)
            for i in range(360):
                time.sleep(0.5)

if __name__ == "__main__":
    # websocket.enableTrace(True)
    ws = WebSocketClient("ws://192.168.0.6:8000/ws/admin/")
    ws.connect()
    ws.start()
