# Django Real-Time Backend

A backend I built for an industrial IoT device. It reads sensors from an STM32 board over serial, pushes live data to clients through WebSockets, and talks to a mobile app over Bluetooth Low Energy.

## Features
- Live sensor and alarm streams with Django Channels (WebSockets)
- REST API with Django REST Framework
- Serial link to the STM32 firmware for readings and commands
- BLE agent for device setup and control
- Scheduled reporting with django-crontab

## Tech
Python, Django 3.2, Channels, DRF, pyserial, bluezero. Runs on a Raspberry Pi CM4 with a SIM7600G 4G module.

## Run it
```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py crontab add
python manage.py runserver
```
