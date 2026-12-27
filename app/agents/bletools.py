# Adapted by Ala Rmida from the cputemp BLE GATT example by Douglas Otwell
# Depricated version of bluetooth handler, keeping it for now , to be removed when new module is fully tested

import dbus
try:
    from gi.repository import GObject
except ImportError:
    import gobject as GObject

BLUEZ_SERVICE_NAME = "org.bluez"
LE_ADVERTISING_MANAGER_IFACE = "org.bluez.LEAdvertisingManager1"
DBUS_OM_IFACE = "org.freedesktop.DBus.ObjectManager"


class BleTools:
    """A class for Bluetooth Low Energy (BLE) tools and utilities."""

    @classmethod
    def get_bus(cls) -> dbus.bus.BusConnection:
        """Returns the system bus connection for DBus."""
        bus = dbus.SystemBus()
        return bus

    @classmethod
    def find_adapter(cls, bus: dbus.bus.BusConnection) :
        """Finds the BLE adapter and returns its object path.

        Args:
            bus: The system bus connection for DBus.

        Returns:
            The object path of the BLE adapter or None if not found.
        """
        remote_om = dbus.Interface(bus.get_object(
            BLUEZ_SERVICE_NAME, "/"), DBUS_OM_IFACE)
        objects = remote_om.GetManagedObjects()

        for o, props in objects.items():
            if LE_ADVERTISING_MANAGER_IFACE in props:
                return o

        return None

    @classmethod
    def power_adapter(cls) -> None:
        """Powers on the BLE adapter."""
        adapter = cls.find_adapter(cls.get_bus())
        adapter_props = dbus.Interface(cls.get_bus().get_object(BLUEZ_SERVICE_NAME, adapter),
                                       "org.freedesktop.DBus.Properties")
        adapter_props.Set("org.bluez.Adapter1", "Powered", dbus.Boolean(1))
