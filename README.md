# Vigil – IoT Security Monitoring System

![Flask](https://img.shields.io/badge/Flask-Backend-blue)
![PubNub](https://img.shields.io/badge/PubNub-Realtime-purple)
![AWS](https://img.shields.io/badge/AWS-Cloud-orange)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Database-blue)
![Nginx](https://img.shields.io/badge/Nginx-Web%20Server-green)
![Python](https://img.shields.io/badge/Python-3.x-yellow)

Vigil is an IoT-based security monitoring system.  
The system combines a Raspberry Pi motion-detection device with a cloud-hosted Flask web application, enabling real-time monitoring, alerts, and secure remote control using PubNub.

---

## Project Overview

The system consists of:
- A Raspberry Pi with a PIR motion sensor and camera
- A Flask-based web application deployed on AWS
- A PostgreSQL database for persistent storage
- PubNub for real-time communication between the IoT device and the web server

When motion is detected, the device automatically captures photos, uploads them to the server, and publishes events that are displayed live on the web dashboard.

---

## Technologies Used

Backend and Web:
- Python 3
- Flask
- Flask-Login
- SQLAlchemy
- Gunicorn
- Nginx

IoT and Communication:
- Raspberry Pi
- PIR motion sensor
- Camera module
- PubNub Publish/Subscribe
- PubNub Access Manager (PAM)

Database and Cloud:
- PostgreSQL (AWS RDS)
- AWS EC2
- Custom domain with HTTPS (Let’s Encrypt)

Frontend:
- HTML5
- CSS (custom + utility classes)
- Bootstrap Icons
- JavaScript (fetch API, polling)

---

## System Architecture

The architecture is composed of four main components:

1. IoT Device (Raspberry Pi)
2. Web Server (Flask on AWS EC2)
3. Database (PostgreSQL on AWS RDS)
4. PubNub Realtime Messaging Layer

### Data Flow

- The Raspberry Pi detects motion using a PIR sensor
- The device captures photos automatically
- Photos are uploaded to the Flask backend using a secure upload token
- Events are published to PubNub event channels
- The Flask backend listens to PubNub events and stores them in the database
- The web dashboard fetches and displays events and photos in near real time
- User commands (ARM / DISARM) are sent from the dashboard to the device via PubNub command channels

---

## Deployment

The web application is deployed to AWS with the following setup:

- AWS EC2 instance running Ubuntu
- Nginx as a reverse proxy
- Gunicorn as the WSGI application server
- PostgreSQL hosted on AWS RDS
- Custom domain secured with HTTPS using Let’s Encrypt

The application remains accessible after submission for testing.

---

## PubNub Integration

PubNub is used to enable real-time communication between the web server and the IoT device.

- Each device has a unique DEVICE_ID
- Separate PubNub channels are used for:
  - Device commands
  - Device events
- The IoT device subscribes to command channels
- The web server publishes commands and subscribes to event channels
- PubNub Access Manager (PAM) tokens are used to restrict publish and subscribe permissions
- All PubNub traffic is encrypted using TLS

---

## Security Implementation

Security was a core consideration in the design of the system.

### IoT Device Security
- The Raspberry Pi does not expose any inbound ports
- The device communicates outbound-only
- Device identity is enforced using a unique DEVICE_ID
- Sensitive values are stored in environment variables
- The device only accepts commands for its assigned ID

### Access to the IoT Device
- No direct internet access to the device
- Commands are received only via PubNub
- Unauthorized commands are ignored

### Communication Security
- PubNub communication uses TLS encryption
- Publish and subscribe keys are required
- Optional PAM tokens restrict channel access
- HTTP photo uploads require a valid upload token

### Web Server Security
- HTTPS enforced across the entire site
- Flask-Login used for user authentication
- Protected routes require authentication
- Session management handled securely
- Nginx used as a reverse proxy

### Database Security
- PostgreSQL hosted on AWS RDS
- Database credentials stored in environment variables
- Database access restricted to the EC2 instance
- AWS RDS provides encryption at rest

### Data in Transit
- HTTPS for all web traffic
- TLS encryption for PubNub messaging
- Token-based authentication for uploads and image access

### Data at Rest
- User passwords are hashed before storage
- Database records protected by access control
- Uploaded images stored securely on the server filesystem

---

## Prototype Features

- Motion detection using PIR sensor
- Automatic photo capture on motion
- Live event feed on the dashboard
- Intruder alert notifications
- ARM / DISARM remote commands
- Secure image upload and viewing
- Device heartbeat monitoring
- User authentication and session management

---

## Version Control

Git was used throughout development to track progress.  
Commits were structured to reflect logical development steps including:

- Backend setup
- Authentication
- PubNub integration
- Device communication
- Security improvements
- UI and dashboard enhancements
- Deployment configuration

---

## Running the Web Application Locally

1. Clone the repository
2. Create and activate a virtual environment
3. Install dependencies
4. Configure environment variables
5. Run the Flask application

The production deployment uses Gunicorn and Nginx.

---

## IoT Device Setup (Summary)

- Raspberry Pi running Python 3
- PIR sensor and camera connected
- Device script reads environment variables
- Publishes events and uploads images securely
- Subscribes to PubNub command channels
- Runs continuously to monitor motion

---


