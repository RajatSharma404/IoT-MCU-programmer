from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
import random
import math
from threading import Thread
import time

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Global state for all components
COMPONENT_STATES = {
    'esp32': {
        'status': 'online',
        'uptime': 0,
        'temperature': 35.0,
        'memory_free': 200000
    },
    'sensors': {
        'dht22': {
            'status': 'online',
            'temperature': 23.5,
            'humidity': 45.0
        },
        'motion': {
            'status': 'online',
            'detected': False,
            'last_detection': None
        },
        '9dof': {
            'status': 'online',
            'acceleration': {'x': 0.0, 'y': 0.0, 'z': 9.81},
            'gyroscope': {'x': 0.0, 'y': 0.0, 'z': 0.0}
        }
    },
    'actuators': {
        'servo': {
            'status': 'ready',
            'angle': 90,
            'target_angle': 90
        },
        'motor': {
            'status': 'stopped',
            'speed': 0,
            'direction': 'none'
        }
    },
    'display': {
        'status': 'on',
        'text': 'System Online',
        'backlight': 100
    },
    'leds': {
        'status': 'on',
        'strip': ['off'] * 10,  # 10 LEDs in strip
        'brightness': 50
    }
}

def run_simulation():
    """Background thread to simulate component behavior"""
    while True:
        try:
            # Simulate ESP32
            COMPONENT_STATES['esp32']['uptime'] += 1
            COMPONENT_STATES['esp32']['temperature'] = 35.0 + random.uniform(-0.5, 0.5)
            COMPONENT_STATES['esp32']['memory_free'] = 200000 + random.randint(-1000, 1000)

            # Simulate DHT22
            hour_of_day = datetime.now().hour
            base_temp = 20 + 5 * math.sin(math.pi * hour_of_day / 12)  # Temperature varies through day
            COMPONENT_STATES['sensors']['dht22']['temperature'] = round(base_temp + random.uniform(-0.5, 0.5), 1)
            COMPONENT_STATES['sensors']['dht22']['humidity'] = round(45 + random.uniform(-2, 2), 1)

            # Simulate 9DOF
            for axis in ['x', 'y', 'z']:
                # Add small random movements
                COMPONENT_STATES['sensors']['9dof']['acceleration'][axis] += random.uniform(-0.1, 0.1)
                # Dampen movement
                COMPONENT_STATES['sensors']['9dof']['acceleration'][axis] *= 0.95
                if axis == 'z' and abs(COMPONENT_STATES['sensors']['9dof']['acceleration'][axis] - 9.81) > 0.5:
                    COMPONENT_STATES['sensors']['9dof']['acceleration'][axis] = 9.81

            # Simulate motion sensor with random detections
            if random.random() < 0.1:  # 10% chance of motion event
                COMPONENT_STATES['sensors']['motion']['detected'] = not COMPONENT_STATES['sensors']['motion']['detected']
                if COMPONENT_STATES['sensors']['motion']['detected']:
                    COMPONENT_STATES['sensors']['motion']['last_detection'] = datetime.now().isoformat()

            # Simulate servo movement
            servo = COMPONENT_STATES['actuators']['servo']
            if servo['angle'] != servo['target_angle']:
                diff = servo['target_angle'] - servo['angle']
                step = min(abs(diff), 5) * (1 if diff > 0 else -1)
                servo['angle'] += step
                servo['status'] = 'moving'
            else:
                servo['status'] = 'ready'

            # Simulate motor
            motor = COMPONENT_STATES['actuators']['motor']
            if motor['speed'] > 0:
                motor['status'] = 'running'
            else:
                motor['status'] = 'stopped'

            time.sleep(1)  # Update every second
        except Exception as e:
            print(f"Simulation error: {e}")
            time.sleep(1)

@app.route('/')
def home():
    """Server root - shows available endpoints"""
    return jsonify({
        'status': 'running',
        'simulator': 'active',
        'endpoints': {
            '/': 'This help message',
            '/api/status/<component>': 'Get component status (e.g., sensors.dht22)',
            '/api/command': 'Send commands to components'
        },
        'components': {
            'esp32': 'Main controller status',
            'sensors.dht22': 'Temperature and humidity',
            'sensors.motion': 'Motion detection',
            'sensors.9dof': 'Acceleration and gyroscope',
            'actuators.servo': 'Servo motor control',
            'actuators.motor': 'DC motor control',
            'display': 'LCD display',
            'leds': 'LED strip control'
        }
    })

@app.route('/api/status/<path:component>')
def get_status(component):
    """Get component status with dot notation support"""
    try:
        # Split path and traverse the state dictionary
        parts = component.split('.')
        current = COMPONENT_STATES
        for part in parts:
            current = current[part]
        return jsonify(current)
    except KeyError:
        return jsonify({'error': 'Component not found'}), 404

def handle_command(component, command, params):
    """Handle component commands with simulation"""
    time.sleep(random.uniform(0.1, 0.3))  # Simulate network delay
    
    if random.random() < 0.05:  # 5% chance of random failure
        raise Exception("Communication timeout")

    result = {'success': True}

    if component == 'actuators.servo':
        if command == 'set_angle':
            angle = params.get('angle', 90)
            if not 0 <= angle <= 180:
                raise Exception("Angle must be between 0 and 180")
            COMPONENT_STATES['actuators']['servo']['target_angle'] = angle
            result['message'] = f"Moving servo to {angle} degrees"

    elif component == 'actuators.motor':
        if command == 'set_speed':
            speed = params.get('speed', 0)
            if not -100 <= speed <= 100:
                raise Exception("Speed must be between -100 and 100")
            COMPONENT_STATES['actuators']['motor']['speed'] = speed
            COMPONENT_STATES['actuators']['motor']['direction'] = 'forward' if speed > 0 else 'reverse' if speed < 0 else 'none'
            result['message'] = f"Motor speed set to {speed}"

    elif component == 'display':
        if command == 'set_text':
            text = params.get('text', '')
            COMPONENT_STATES['display']['text'] = text
            result['message'] = f"Display updated: {text}"
        elif command == 'set_backlight':
            brightness = params.get('brightness', 100)
            COMPONENT_STATES['display']['backlight'] = brightness
            result['message'] = f"Backlight set to {brightness}%"

    elif component == 'leds':
        if command == 'set_pattern':
            pattern = params.get('pattern', [])
            if len(pattern) != len(COMPONENT_STATES['leds']['strip']):
                raise Exception(f"Pattern must be {len(COMPONENT_STATES['leds']['strip'])} LEDs long")
            COMPONENT_STATES['leds']['strip'] = pattern
            result['message'] = "LED pattern updated"
        elif command == 'set_brightness':
            brightness = params.get('brightness', 50)
            COMPONENT_STATES['leds']['brightness'] = brightness
            result['message'] = f"LED brightness set to {brightness}%"

    return result

@app.route('/api/command', methods=['POST'])
def send_command():
    """Handle component commands"""
    data = request.get_json()
    if not data or 'component' not in data or 'command' not in data:
        return jsonify({'error': 'Missing component or command'}), 400

    component = data['component']
    command = data['command']
    params = data.get('parameters', {})

    try:
        result = handle_command(component, command, params)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 400

if __name__ == '__main__':
    # Start simulation thread
    simulator = Thread(target=run_simulation, daemon=True)
    simulator.start()
    
    # Start server
    print("🚀 IoT Server & Simulator starting...")
    print("📡 Endpoints:")
    print("   GET  http://localhost:5001/")
    print("   GET  http://localhost:5001/api/status/<component>")
    print("   POST http://localhost:5001/api/command")
    print("\n💡 Example components:")
    print("   - sensors.dht22")
    print("   - sensors.motion")
    print("   - sensors.9dof")
    print("   - actuators.servo")
    print("   - actuators.motor")
    print("   - display")
    print("   - leds")
    print("✨ Simulation active - all components will update automatically")
    
    app.run(debug=True, port=5001, host='0.0.0.0')