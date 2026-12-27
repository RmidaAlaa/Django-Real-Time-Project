# Adapted by Ala Rmida from the cputemp BLE GATT example by Douglas Otwell
# Depricated version of bluetooth handler, keeping it for now , to be removed when new module is fully tested
import dbus, time, RPi.GPIO, random
from .advertisement import Advertisement
from .service import Application, Service, Characteristic, Descriptor
from random import randint
import json
GATT_CHRC_IFACE = "org.bluez.GattCharacteristic1"
NOTIFY_TIMEOUT = 5000

class RPi4Advertisement(Advertisement):
    def __init__(self, index):
        Advertisement.__init__(self, index, "peripheral")
        self.add_local_name("KU001619000005")
        self.include_tx_power = True

class RPi4Service(Service):
    THERMOMETER_SVC_UUID = "00000001-710e-4a5b-8d75-3e5b444bc3cf"

    def __init__(self, index):
        self.TX = "0"
        Service.__init__(self, index, self.THERMOMETER_SVC_UUID, True)
        self.add_characteristic(TempCharacteristic(self))
        self.add_characteristic(UnitCharacteristic(self))

    def get_TX(self):
        return self.TX

    def set_TX(self, TX):
        self.TX = TX

class TempCharacteristic(Characteristic):
    TEMP_CHARACTERISTIC_UUID = "00000002-710e-4a5b-8d75-3e5b444bc3cf"

    def __init__(self, service):
        self.notifying = False

        Characteristic.__init__(
                self, self.TEMP_CHARACTERISTIC_UUID,
                ["notify", "read"], service)
        self.add_descriptor(TempDescriptor(self))

    def get_values(self):
        value = []
        t = 20
        strtemp = json.dumps({
            "TT1" : randint(20, 35),
            "HT1" : randint(30, 60)
        })
        print("sending", strtemp)
        for c in strtemp:
            value.append(dbus.Byte(c.encode()))
        return value

    def set_temperature_callback(self):
        if self.notifying:
            print("notifing")
            value = randint(20, 70)
            print(value)
            
            self.PropertiesChanged(GATT_CHRC_IFACE,{ "value": value}, [])
        return self.notifying

    def StartNotify(self):
        if self.notifying:
            return
        self.notifying = True
        value = 30
        self.PropertiesChanged(GATT_CHRC_IFACE, {"Value": value}, [])
        self.add_timeout(NOTIFY_TIMEOUT, self.set_temperature_callback)
        
    def StopNotify(self):
        self.notifying = False

    def ReadValue(self, options):
        value = self.get_values()
        return value

class TempDescriptor(Descriptor):
    TEMP_DESCRIPTOR_UUID = "2901"
    TEMP_DESCRIPTOR_VALUE = "DHTT Temperature"

    def __init__(self, characteristic):
        Descriptor.__init__(
                self, self.TEMP_DESCRIPTOR_UUID,
                ["read"],
                characteristic)

    def ReadValue(self, options):
        value = []
        desc = self.TEMP_DESCRIPTOR_VALUE

        for c in desc:
            value.append(dbus.Byte(c.encode()))
        return value

class UnitCharacteristic(Characteristic):
    UNIT_CHARACTERISTIC_UUID = "00000003-710e-4a5b-8d75-3e5b444bc3cf"

    def __init__(self, service):
        Characteristic.__init__(
                self, self.UNIT_CHARACTERISTIC_UUID,
                ["write"], service)
        self.add_descriptor(UnitDescriptor(self))

    def WriteValue(self, value, options):
        
        val = str(value[0])
        print("unit write value", val)
        self.handle_msg(val)    
      
    
    
    def handle_msg(self, value):
        pass


class UnitDescriptor(Descriptor):
    UNIT_DESCRIPTOR_UUID = "2901"
    UNIT_DESCRIPTOR_VALUE = "Command Unit"

    def __init__(self, characteristic):
        Descriptor.__init__(
                self, self.UNIT_DESCRIPTOR_UUID,
                ["read"],
                characteristic)

    def ReadValue(self, options):
        value = []
        desc = self.UNIT_DESCRIPTOR_VALUE

        for c in desc:
            value.append(dbus.Byte(c.encode()))

        return value



#############
if __name__ == "__main__" :
    
    app = Application()
    app.add_service(RPi4Service(0))
    app.register()
    adv = RPi4Advertisement(0)
    adv.register()
    try:
        app.run()

    except KeyboardInterrupt:
        app.quit()

