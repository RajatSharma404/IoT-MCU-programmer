# IoT Device Simulator

A Flask-based IoT device simulator that emulates various IoT components and sensors with realistic behavior.

## Features

- Simulates multiple IoT devices and sensors
- Real-time data updates
- RESTful API endpoints
- Component state management
- Command logging
- CORS enabled

## Components Simulated

- 9DOF Sensor
- DHT22 Temperature/Humidity Sensor
- Motion Sensor
- ESP32
- Servo Motor
- MG990S Motor
- Screen
- R4 Arduino
- LEDs
- Diodes

## API Endpoints

- `GET /` - API documentation
- `GET /api/status/<component>` - Get component status
- `POST /api/command` - Send command to component
- `GET /api/logs` - Get all command logs
- `GET /api/logs/<component>` - Get logs for specific component
- `POST /api/reset` - Reset all components

## Setup

1. Create a virtual environment:

```bash
python -m venv env
```

2. Activate the virtual environment:

```bash
# Windows
.\env\Scripts\activate
# Linux/Mac
source env/bin/activate
```

3. Install dependencies:

```bash
pip install flask flask-cors
```

4. Run the server:

```bash
python server.py
```

The server will start on http://localhost:5001

## Testing

Use curl or any HTTP client to test the endpoints. Example:

```bash
# Get component status
curl http://localhost:5001/api/status/dht22_sensor

# Send a command
curl -X POST http://localhost:5001/api/command \
  -H "Content-Type: application/json" \
  -d '{"component":"servo_motor","command":"rotate","parameters":{"angle":90}}'
```
