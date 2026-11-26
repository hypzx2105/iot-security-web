# Vigil

Vigil is a small home security system I built on my own for the IoT Development module in third year at DkIT. A Raspberry Pi with a motion sensor, a camera and a buzzer watches a room, and this Flask web app on AWS shows what is happening in real time. When the Pi detects motion it sounds the alarm, takes photos and sends them to the server, and from the dashboard you can arm or disarm it from anywhere.

This repository is the web side. The code that runs on the Raspberry Pi is in [iot-security-device](https://github.com/hypzx2105/iot-security-device). During the project the app was live at vigil.website.

![Vigil dashboard](docs/dashboard.png)

## How it works

![System architecture](docs/system-architecture.png)

The Pi never accepts incoming connections, everything goes out from it. Photos are sent to the Flask API over HTTPS with an upload token, and events like motion_detected are published to a PubNub channel. The server listens on that channel, saves the events in PostgreSQL and the dashboard asks for the latest ones every few seconds. When you press ARM or DISARM the server publishes the command on a second channel that only the Pi is subscribed to.

| Part | What I used |
|---|---|
| Web app | Python, Flask, Flask-Login, SQLAlchemy, Jinja2 templates, Bootstrap |
| Real time messaging | PubNub with Access Manager (PAM) tokens |
| Database | PostgreSQL on AWS RDS |
| Hosting | AWS EC2 with Ubuntu, Gunicorn, Nginx as reverse proxy, HTTPS with Let's Encrypt, systemd service |
| Device | Raspberry Pi 4, PIR sensor, Pi camera module, buzzer with a 2N2222 transistor |

## Hardware

![Wiring diagram](docs/wiring-diagram.png)

The PIR sensor is on GPIO17 and the buzzer is driven from GPIO18 through a 2N2222 transistor, because the buzzer needs more current than a GPIO pin can give. The camera module uses the CSI port. The wiring diagram was made in Fritzing.

## Security

Since it is a security product I tried to make the system itself hard to abuse. Each user only sees the events and photos of the devices linked to their account. Photos are not public files, the /uploads route checks that you are logged in and that the photo belongs to one of your devices before it sends the image.

The device endpoints (/api/upload and /api/device/heartbeat) need the X-Upload-Token header. Uploads are limited in size and file type, and the file names go through secure_filename before they are saved. On PubNub the Pi gets a PAM token that only lets it read its own command channel and write to its own event channel, I generate those tokens with scripts_gen_tokens.py.

Passwords are hashed with Werkzeug, and there is also a small JSON API (/api/auth/login and /api/auth/me) that uses JWT tokens that expire. All the secrets, like the database URL, PubNub keys and tokens, come from environment variables and the .env file is ignored by git.

## Screenshots

![Photos taken by the camera](docs/photos.png)
![Event log](docs/events.png)
![Login page](docs/login.png)

The screenshots are from a local run with test events. The photos in them are sample photos from Pexels uploaded through the same /api/upload endpoint the Pi uses.

## Running it locally

You need Python 3. Without a DATABASE_URL the app uses a local SQLite file, so you don't need PostgreSQL to try it.

```
git clone https://github.com/hypzx2105/iot-security-web.git
cd iot-security-web
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python run.py
```

Fill in your own values in .env first and set UPLOAD_FOLDER to a folder on your machine. Then go to http://localhost:5000/register. The first account you create becomes the admin and is linked to the device pi01. The dashboard works without PubNub keys, but you need them for the live events and the ARM and DISARM buttons.

## References

The diagram was made with [draw.io](https://app.diagrams.net/). I also used the [PubNub](https://www.pubnub.com/docs), [Flask](https://flask.palletsprojects.com/) and [AWS](https://docs.aws.amazon.com/) documentation and [Bootstrap Icons](https://icons.getbootstrap.com/).

Iker Arza, DkIT, BSc in Computing in Software Development
