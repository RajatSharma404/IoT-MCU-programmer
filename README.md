<div align="center">

# 🔌 IoT MCU Programmer

### A Flask-based IoT Device Simulator with Real-Time Component Emulation

[![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-2.0+-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![React](https://img.shields.io/badge/React-18+-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://reactjs.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](https://opensource.org/licenses/MIT)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=for-the-badge)](http://makeapullrequest.com)

</div>

---

## 📖 Table of Contents

- [About](#-about)
- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [Components Simulated](#-components-simulated)
- [API Endpoints](#-api-endpoints)
- [Getting Started](#-getting-started)
  - [Prerequisites](#prerequisites)
  - [Installation](#installation)
- [Usage & Testing](#-usage--testing)
- [Dashboard](#-dashboard)
- [Contributing](#-contributing)

---

## 🧠 About

**IoT MCU Programmer** is a full-stack IoT device simulator that emulates a wide range of real-world IoT components and sensors with realistic, dynamic behavior. It provides a RESTful API backend powered by Flask and a live React dashboard for monitoring and controlling simulated devices — all without needing any physical hardware.

Perfect for:
- 🧪 Rapid prototyping of IoT systems
- 🎓 Learning IoT and embedded systems concepts
- 🛠️ Testing IoT application logic entirely in software

---

## ✨ Features

| Feature | Description |
|---|---|
| 🔁 **Real-Time Simulation** | Live state updates for all connected components |
| 📡 **RESTful API** | Clean, predictable endpoints for status checks and commands |
| 📊 **React Dashboard** | Visual monitor with component state cards |
| 📋 **Command Logging** | Full audit trail per component |
| 🔒 **CORS Enabled** | Seamless frontend–backend integration out of the box |
| ♻️ **Reset Support** | Restore all components to their default state instantly |

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python · Flask · Flask-CORS |
| Frontend | React (JSX) · HTML5 |
| API Style | REST |
| Dev Server | `localhost:5001` |

---

## 🔩 Components Simulated

| Component | Type |
|---|---|
| **9DOF Sensor** | IMU — Accelerometer / Gyroscope / Magnetometer |
| **DHT22** | Temperature & Humidity Sensor |
| **Motion Sensor** | PIR / Presence Detection |
| **ESP32** | Wi-Fi + Bluetooth Microcontroller |
| **Servo Motor** | Positional Actuator |
| **MG990S Motor** | High-Torque DC Geared Motor |
| **Screen** | Display Output |
| **R4 Arduino** | Arduino UNO R4 Microcontroller |
| **LEDs** | Digital Output Indicators |
| **Diodes** | Circuit Protection Element |

---

## 🌐 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Interactive API documentation |
| `GET` | `/api/status/<component>` | Get the current state of a component |
| `POST` | `/api/command` | Send a command to a component |
| `GET` | `/api/logs` | Retrieve all command logs |
| `GET` | `/api/logs/<component>` | Retrieve logs for a specific component |
| `POST` | `/api/reset` | Reset all components to their default state |

---

## 🚀 Getting Started

### Prerequisites

- Python **3.8+**
- `pip` package manager
- Node.js *(optional — only needed if running the React dashboard standalone)*

### Installation

**1. Clone the repository**
```bash
git clone https://github.com/RajatSharma404/IoT-MCU-programmer.git
cd IoT-MCU-programmer
```

**2. Create and activate a virtual environment**
```bash
# Create the environment
python -m venv env

# Activate — Windows
.\env\Scripts\activate

# Activate — Linux / macOS
source env/bin/activate
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

**4. Start the server**
```bash
python server.py
```

> ✅ The API server will be live at **http://localhost:5001**

---

## 🧪 Usage & Testing

Use `curl`, [Postman](https://www.postman.com/), or any HTTP client to interact with the API.

**Get the status of the DHT22 sensor**
```bash
curl http://localhost:5001/api/status/dht22_sensor
```

**Rotate the servo motor to 90°**
```bash
curl -X POST http://localhost:5001/api/command \
  -H "Content-Type: application/json" \
  -d '{"component":"servo_motor","command":"rotate","parameters":{"angle":90}}'
```

**Reset all components to default**
```bash
curl -X POST http://localhost:5001/api/reset
```

**View all logs**
```bash
curl http://localhost:5001/api/logs
```

---

## 📊 Dashboard

The project ships with two dashboard options:

| Option | File | Description |
|---|---|---|
| ⚛️ React Component | `DashBoard.jsx` | Full component-based UI for integration into a React app |
| 🌐 HTML Dashboard | `dashboard.html` | Standalone browser dashboard — no build step required |

To use the HTML dashboard, simply open `dashboard.html` in your browser while the Flask server is running at `localhost:5001`.

---

## 🤝 Contributing

Contributions are always welcome! Here's how to get involved:

1. **Fork** the repository
2. **Create** your feature branch:
   ```bash
   git checkout -b feature/amazing-feature
   ```
3. **Commit** your changes:
   ```bash
   git commit -m 'Add amazing feature'
   ```
4. **Push** to your branch:
   ```bash
   git push origin feature/amazing-feature
   ```
5. **Open a Pull Request** and describe what you've added or fixed

---

<div align="center">

Made with ❤️ by [RajatSharma404](https://github.com/RajatSharma404)

</div>
