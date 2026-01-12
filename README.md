# Vigil – IoT Security Monitoring System

![Python](https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-Backend-000000?logo=flask&logoColor=white)
![PubNub](https://img.shields.io/badge/PubNub-Realtime-4A90E2?logo=pubnub&logoColor=white)
![AWS](https://img.shields.io/badge/AWS-Cloud-FF9900?logo=amazonaws&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Database-336791?logo=postgresql&logoColor=white)
![Nginx](https://img.shields.io/badge/Nginx-Reverse%20Proxy-009639?logo=nginx&logoColor=white)

Vigil is an IoT-based security monitoring system developed as part of the IoT Development CA  
(Year 3, BSc (Honours) in Computing in Software Development).

The project integrates a Raspberry Pi–based motion detection device with a cloud-hosted Flask web application.  
Real-time communication between the device and the web application is handled using PubNub, enabling secure monitoring, alerts, and remote control through a web dashboard.

##Website link

https://vigil.website/login

---

## Project Overview

The system is composed of:

- A Raspberry Pi acting as the IoT security device
- A Flask web application deployed on AWS
- A PostgreSQL database for persistent storage
- PubNub as the real-time messaging layer

When motion is detected, the IoT device automatically captures images, uploads them securely to the backend, and publishes events that are displayed on the web dashboard in near real time.  
Users can arm or disarm the system remotely through the dashboard.

---

## Technologies Used

### Backend and Web Application
- Python 3
- Flask
- Flask-Login
- SQLAlchemy ORM
- Gunicorn
- Nginx (reverse proxy)

### IoT and Communication
- Raspberry Pi
- PIR motion sensor (GPIO)
- Raspberry Pi camera module
- PubNub Publish/Subscribe
- PubNub Access Manager (PAM)

### Database and Cloud
- PostgreSQL
- AWS RDS
- AWS EC2
- Custom domain with HTTPS (Let’s Encrypt)

### Frontend
- HTML5 (Jinja2 templates)
- CSS (custom styles)
- Bootstrap Icons (CDN)
- JavaScript (Fetch API and polling for near real-time updates)

---

## System Architecture

The system architecture consists of four main components:

1. IoT Device (Raspberry Pi)
2. Web Server (Flask application running on AWS EC2)
3. Database (PostgreSQL hosted on AWS RDS)
4. PubNub Real-Time Messaging Layer

The diagram below illustrates the architecture and the flow of data through the system.

![System Architecture Diagram](docs/system-architecture.png)

---

## Data Flow Summary

- The Raspberry Pi detects motion using a PIR sensor
- The device captures photos automatically using the camera module
- Photos are uploaded to the Flask backend using HTTPS and a secure upload token
- The device publishes motion and status events to PubNub event channels
- The Flask backend listens for events and stores relevant data in PostgreSQL
- The web dashboard retrieves and displays events and photos
- User commands (ARM / DISARM) are sent from the dashboard to the device through PubNub command channels

---

## Deployment

The web application is deployed on AWS with the following configuration:

- Ubuntu-based AWS EC2 instance
- Nginx used as a reverse proxy
- Gunicorn used as the WSGI application server
- PostgreSQL database hosted on AWS RDS
- Custom domain secured with HTTPS using Let’s Encrypt

The application is configured as a systemd service to ensure it starts automatically and remains available after server reboots.

---

## PubNub Integration

PubNub is used to facilitate real-time communication between the IoT device and the backend.

- Each device is identified using a unique `DEVICE_ID`
- Separate PubNub channels are used for:
  - Device command messages
  - Device event messages
- The IoT device subscribes only to its assigned command channel
- The backend publishes commands and subscribes to event channels
- PubNub Access Manager (PAM) tokens restrict publish and subscribe permissions
- All PubNub communication is encrypted using TLS

---

## Security Implementation

Security was a core consideration throughout the design of the system.

### IoT Device Security
- The Raspberry Pi exposes no inbound network ports
- Communication is outbound-only
- Sensitive configuration values are stored in environment variables
- Each device is bound to a unique device identifier

### Communication Security
- PubNub messaging is encrypted using TLS
- Publish and subscribe permissions are restricted using PAM tokens
- HTTP endpoints require token-based authentication

### Web Server Security
- HTTPS enforced across the entire application
- Flask-Login used for authenticated user sessions
- Protected routes require login
- Gunicorn runs behind Nginx as a reverse proxy
- Environment variables used for secrets and credentials

### Database Security
- PostgreSQL hosted on AWS RDS
- Database credentials stored in environment variables
- Database access restricted to the EC2 instance
- AWS RDS provides encryption at rest

### Data in Transit and at Rest
- HTTPS for all web traffic
- TLS encryption for PubNub communication
- User passwords are securely hashed before storage
- Uploaded images are protected and require access tokens

---

## Prototype Features

- Motion detection using a PIR sensor
- Automatic photo capture on motion
- Secure image upload to the backend
- Live event feed on the web dashboard
- Intruder alert notifications
- Remote ARM and DISARM functionality
- Device heartbeat monitoring
- User authentication and session management

---

## Version Control

Git was used throughout development to track progress.  
Commits follow clear and descriptive messages aligned with best practices, reflecting logical development steps such as:

- Initial backend setup
- Authentication and authorization
- PubNub integration
- IoT device communication
- Security improvements
- User interface enhancements
- Deployment configuration

---

## IoT Device Setup (Summary)

- Raspberry Pi running Python 3
- PIR sensor and camera module connected via GPIO
- Device script reads configuration from environment variables
- Publishes events and uploads images securely
- Subscribes to PubNub command channels
- Designed to run continuously for motion monitoring

---

## References and Acknowledgements

UI design inspiration:  
https://dribbble.com/shots/25719600-Smart-Home-Management-Mobile-Apps

System architecture diagram tool:  
https://app.diagrams.net/

PubNub documentation:  
https://www.pubnub.com/docs

Flask documentation:  
https://flask.palletsprojects.com/

AWS EC2 and RDS documentation:  
https://docs.aws.amazon.com/

Bootstrap Icons (CDN usage):  
https://icons.getbootstrap.com/

Additional implementation references:
- Stack Overflow discussions
- Official library documentation

Some implementation patterns (such as JWT-based authentication and CDN usage) were informed by prior academic projects completed in earlier modules and adapted for this system.
