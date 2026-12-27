# Author: Ala Rmida
from gi.repository import GLib

# Bluezero modules
from bluezero import adapter
from bluezero import peripheral
from bluezero import device

# constants
UART_SERVICE = '6E400001-B5A3-F393-E0A9-E50E24DCCA9E'
RX_CHARACTERISTIC = '6E400002-B5A3-F393-E0A9-E50E24DCCA9E'
TX_CHARACTERISTIC = '6E400003-B5A3-F393-E0A9-E50E24DCCA9E'


class UARTDevice:
    """
    A class representing a UART device.

    Attributes:
        tx_obj: The transmission object.
    """
    tx_obj = None

    @classmethod
    def on_connect(cls, ble_device: device.Device) -> None:
        """
        A method to handle a device connection.

        Args:
            ble_device: The connected device.
        """
        print("Connected to " + str(ble_device.address))

    @classmethod
    def on_disconnect(cls, adapter_address, device_address) -> None:
        """
        A method to handle a device disconnection.

        Args:
            adapter_address: The adapter address.
            device_address: The device address.
        """
        print("Disconnected from " + device_address)

    @classmethod
    def uart_notify(cls, notifying: bool, characteristic) -> None:
        """
        A method to notify the user when a message is received.

        Args:
            notifying: A boolean indicating whether the message has been received or not.
            characteristic: The received characteristic.
        """
        if notifying:
            cls.tx_obj = characteristic
        else:
            cls.tx_obj = None

    @classmethod
    def update_tx(cls, value: bytes) -> None:
        """
        A method to update the transmission object.

        Args:
            value: The value to be transmitted.
        """
        if cls.tx_obj:
            print("Sending")
            cls.tx_obj.set_value(value)

    @classmethod
    def uart_write(cls, value: bytes, options = None) -> None:
        """
        A method to write to the device.

        Args:
            value: The value to write.
            options: Additional options.
        """
        # To be overridden by a custom implementation
        print('raw bytes:', value)
        print('With options:', options)
        print('Text value:', bytes(value).decode('utf-8'))
        cls.update_tx(value)

    @classmethod
    def uart_read(cls) -> bytes:
        """
        A method to read from the device.

        Returns:
            The received bytes.
        """
        # To be overridden by a custom implementation
        return "TT1:20".encode()

if __name__ == "__main__" :
    ble_uart = peripheral.Peripheral(list(adapter.Adapter.available())[0].address, local_name='BLE UART')
    ble_uart.add_service(srv_id=1, uuid=UART_SERVICE, primary=True)
    ble_uart.add_characteristic(srv_id=1, chr_id=1, uuid=RX_CHARACTERISTIC,
                                value=[], notifying=False,
                                flags=['write', 'write-without-response'],
                                write_callback=UARTDevice.uart_write,
                                read_callback=None,
                                notify_callback=None)
    ble_uart.add_characteristic(srv_id=1, chr_id=2, uuid=TX_CHARACTERISTIC,
                                value=[], notifying=False,
                                flags=['notify', 'read'],
                                notify_callback=UARTDevice.uart_notify,
                                read_callback=UARTDevice.uart_read,
                                write_callback=None)

    ble_uart.on_connect = UARTDevice.on_connect
    ble_uart.on_disconnect = UARTDevice.on_disconnect

    ble_uart.publish()
    target=ble_uart.publish()
    
           


