# Django Real-Time IoT Backend

Backend service I built for an industrial water-generation device. It runs on a Raspberry Pi CM4, talks to the STM32 controller over serial, streams live data to clients through WebSockets, and lets a mobile app configure the device over Bluetooth Low Energy.

## Features

- **Real-time streams** – WebSocket channels for commands, sensor readings and alarms (Django Channels)
- **REST API** – endpoints for device status, filter status and device initialization
- **Serial control** – reads sensors and sends relay commands (compressor, fan, pump, valves, UV) to the STM32 board
- **Bluetooth Low Energy** – BLE agent for device setup and control from a phone
- **Device model** – tracks filters (resin, air, particle, UV, mineralizer), sensors, jobs and logs
- **Daily reports** – scheduled job that sends a report every day at 11:00 (django-crontab)

## Tech Stack

| Layer | Tools |
|-------|-------|
| Backend | Python 3.7, Django 3.2, Django REST Framework |
| Real-time | Django Channels 3 (WebSockets) |
| Hardware I/O | pyserial, bluezero (BLE) |
| Data | SQLite, pandas |
| Hardware | Waveshare CM4 IoT base board, SIM7600G 4G module, STM32 controller |

## Project Structure

```
├── app/
│   ├── agents/          # BLE, device manager, alarms, reports, server communication
│   ├── consumers.py     # WebSocket consumers
│   ├── routing.py       # WebSocket routes
│   ├── models.py        # Device, filters, sensors, logs
│   ├── views.py         # REST endpoints
│   ├── sensors.py       # Serial link to the STM32 board
│   └── daily_contjob.py # Daily report job
├── restapi/             # Django project settings, ASGI/WSGI
├── manage.py
└── requirements.txt
```

## API

**REST**

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/get_device_status/` | Current device status |
| GET | `/get_filter_status/` | Filter usage and status |
| POST | `/init_device/` | Initialize device parameters |

**WebSockets**

| Route | Description |
|-------|-------------|
| `ws/command/` | Send commands and receive device state |
| `ws/sensor/` | Live sensor readings |
| `ws/alarm/` | Alarm notifications |

## Getting Started

### Requirements
- Linux (tested on Raspberry Pi OS)
- Python 3.7+
- A board connected over serial (STM32 firmware: [FreeRtos_STM_Application](https://github.com/RmidaAlaa/FreeRtos_STM_Application))
- Bluetooth adapter (for the BLE agent)

### Installation

```bash
git clone https://github.com/RmidaAlaa/Django-Real-Time-Project.git
cd Django-Real-Time-Project
pip3 install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py crontab add
python manage.py runserver 0.0.0.0:8000
```

## Author

**Ala Rmida** – [GitHub](https://github.com/RmidaAlaa)
