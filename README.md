# Django Real-Time IoT Backend

> On-device backend for a connected industrial machine that processes and dispenses a liquid: a Django + Channels service on a Raspberry Pi CM4 that runs the machine's control loop, reads the STM32 sensor board over serial, and serves the local touchscreen, a BLE phone link and the cloud over WebSockets.

## What it does

The machine has two controllers. An STM32 board ([FreeRtos_STM_Application](https://github.com/RmidaAlaa/FreeRtos_STM_Application)) reads the sensors and switches the relays. This Python service runs on the Linux host next to it and decides *what* the machine should do:

- **Control loop** (`DeviceManager.OnDuty`, background thread) – waits until the device is initialized, checks filters and the serial link, then runs the machine in `economic`, `productive` or `manual` mode: compressor regulation from the valve (`TT2`) and air temperatures, defrost cycles, dispensing and recycling, tank and collector emptying.
- **Serial link to the STM32** (`app/sensors.py`) – finds `/dev/ttyACM*` or `/dev/ttyUSB*`, reads `KEY:value` lines at 9600 baud (`TT1`, `HT1`, `TT2`, `WL`, `LEVEL`, `OTH1`, `OTH2`), checks each value against alarm limits, and sends the STM32's single-character relay commands (for example `C`/`c` for the compressor, `P`/`p` for the pump). Readings are stored every 60 s.
- **Local WebSockets** (Django Channels) for the machine's screen:
  - `ws/command/` – power and dispensing commands, replies with the device status
  - `ws/sensor/` – pushes `TT1`, `HT1` and `WL` when they change
  - `ws/alarm/` – machine and sensor alarm status, `resetAlarm`
- **Cloud WebSocket client** (`agents/serverCommunication.py`) – when LTE or Wi-Fi is enabled, connects to a cloud backend per device ID and handles remote events: power commands, live mode, diagnostic mode, `syncData` (uploads stored readings).
- **BLE peripheral** (bluezero) – advertises a UART-style GATT service named after the device ID, so a phone can send commands and read values.
- **REST endpoints** – device status, filter status, first-time device initialization.
- **Maintenance tracking** – resin, air, particle and UV filters and the mineralizer, each with a usage counter and a `safe` / `warning` / `critical` status.
- **Daily report** – a django-crontab job at 11:00 emails a CSV of the day's sensor values.

## Architecture

```mermaid
flowchart LR
    subgraph HOST["Raspberry Pi CM4 – Django 3.2 + Channels (ASGI)"]
        DM["DeviceManager<br/>control loop thread"]
        SEN["Sensors<br/>serial reader thread"]
        CONS["Channels consumers<br/>ws/command · ws/sensor · ws/alarm"]
        REST["REST views<br/>status · filters · init"]
        CLOUD["WebSocketClient<br/>cloud link"]
        BLE["BLE UART peripheral<br/>(bluezero)"]
        DB[("SQLite<br/>Device · filters · readings")]
        CRON["django-crontab<br/>daily report 11:00"]
    end

    STM["STM32F410 board<br/>sensors + relays"] -- "KEY:value lines, 9600 baud" --> SEN
    SEN -- "1-char relay commands" --> STM
    SEN --> DM
    DM --> SEN
    SEN --> DB
    DM --> DB
    REST --> DB
    CRON --> DB
    SCREEN["Local touchscreen UI"] <--> CONS
    SCREEN --> REST
    CONS <--> DM
    PHONE["Phone app"] <-- BLE GATT --> BLE
    BLE <--> DM
    CLOUD <--> DM
    CLOUD <-- "WebSocket over LTE / Wi-Fi" --> SERVER["Cloud backend"]
    CRON -- "CSV by email" --> MAIL["Report recipients"]
```

### Sensor data flow

```mermaid
sequenceDiagram
    participant STM as STM32 board
    participant S as Sensors thread
    participant A as AlarmHandler
    participant DB as SQLite
    participant WS as ws/sensor consumer
    participant UI as Touchscreen UI
    loop every 2 s (firmware report)
        STM->>S: "TT1:24.00", "WL:3.71", ...
        S->>A: check_alarm(sensor, value)
        S->>S: currentReadings[sensor] = value
        opt 60 s since last save
            S->>DB: save readings + device state
        end
    end
    loop every 2 s or more while connected
        WS->>S: get_sensor_list(TT1, HT1, WL)
        WS-->>UI: changed values only
    end
```

## Tech stack

| Layer | Tools |
|-------|-------|
| Backend | Python 3, Django 3.2, Django REST Framework, django-cors-headers |
| Real time | Django Channels 3 (local WebSockets), websocket-client (cloud link) |
| Hardware I/O | pyserial, bluezero (BLE GATT peripheral on BlueZ) |
| Data | SQLite, pandas (CSV reports) |
| Scheduling | django-crontab |

## REST API

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/get_device_status/` | `{"status": true}` when the device has been initialized |
| GET | `/get_filter_status/` | Air, particle and UV filter records |
| POST | `/init_device/` | First-time setup, form fields `id`, `lte`, `ble`, `wifi`, `deviceType` |

## Build and run

> **Note:** `app/serializers.py` is imported by `consumers.py`, `views.py` and `sensors.py` but is not in the repository, so the project does not start as committed.

Requirements: Linux with BlueZ (tested target: Raspberry Pi OS on a CM4), Python 3, a serial connection to the STM32 board, a Bluetooth adapter.

```bash
git clone https://github.com/RmidaAlaa/Django-Real-Time-Project.git
cd Django-Real-Time-Project
pip3 install -r requirements.txt
python manage.py migrate
python manage.py crontab add                 # daily report job
python manage.py runserver 0.0.0.0:8000      # Channels serves HTTP and WebSockets
```

The control loop waits until the device is initialized with `POST /init_device/`.

## Project structure

```
├── app/
│   ├── agents/
│   │   ├── deviceManager.py       # Control loop, modes, defrost, dispensing, cloud and BLE handlers
│   │   ├── serverCommunication.py # Cloud WebSocket client
│   │   ├── bleAgent.py            # BLE UART service
│   │   ├── alarm.py, deviceState.py
│   │   ├── reportAgent.py         # CSV report generation
│   │   └── configureDevice.py     # First-time device setup
│   ├── consumers.py   # WebSocket consumers
│   ├── routing.py     # WebSocket routes
│   ├── sensors.py     # Serial link to the STM32 board
│   ├── models.py      # Device, filters, expander, readings
│   ├── views.py, urls.py
│   └── daily_contjob.py
├── restapi/           # Django settings, ASGI/WSGI
├── manage.py
└── requirements.txt
```

## Author

**Ala Rmida** – [GitHub](https://github.com/RmidaAlaa)
