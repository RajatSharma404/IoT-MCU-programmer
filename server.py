from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
import random
import math
from threading import Thread
import time
import random
import math
from threading import Thread
import time

app = Flask(__name__)

# Enable CORS for all routes
CORS(app)  # Enable CORS for all routes, not just /api/*

# Basic index route
@app.route('/')
def home():
    return jsonify({
        'status': 'running',
        'simulator': 'active',
        'endpoints': {
            '/': 'This help message',
            '/api/status/<component>': 'Get component status',
            '/api/command': 'Send commands to components'
        }
    })

@app.route('/')
def index():
    """Root endpoint that shows API documentation"""
    return jsonify({
        'name': 'IoT Control API',
        'version': '1.0',
        'endpoints': {
            '/api/status/<component>': 'GET - Get status of a specific component',
            '/api/command': 'POST - Send command to a component',
            '/api/logs': 'GET - Get all command logs',
            '/api/logs/<component>': 'GET - Get logs for specific component',
            '/api/reset': 'POST - Reset all components to default state'
        },
        'components': list(COMPONENT_STATES.keys())
    })

# CSV Log file
LOG_FILE = 'iot_commands.csv'
STATES_FILE = 'component_states.json'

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

# Component simulation thread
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
    
    if component == '9dof_sensor':
        # Simulate gentle motion
        current_state['data']['x'] += random.uniform(-0.1, 0.1)
        current_state['data']['y'] += random.uniform(-0.1, 0.1)
        current_state['data']['z'] += random.uniform(-0.1, 0.1)
    
    elif component == 'dht22_sensor':
        # Simulate temperature and humidity changes
        current_state['temp'] += random.uniform(-0.5, 0.5)
        current_state['temp'] = round(max(18, min(30, current_state['temp'])), 1)
        current_state['humid'] += random.uniform(-1, 1)
        current_state['humid'] = round(max(30, min(70, current_state['humid'])), 1)
    
    elif component == 'motion_sensor':
        # Randomly trigger motion detection
        if random.random() < 0.1:  # 10% chance of motion
            current_state['detected'] = not current_state['detected']
    
    elif component == 'esp32':
        # Increment uptime
        current_state['uptime'] += 1
    
    return current_state

def init_csv():
    """Initialize CSV log file with headers"""
    if not os.path.exists(LOG_FILE):
        with open(LOG_FILE, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([
                'Timestamp', 'Command_ID', 'Component', 'Command', 
                'Parameters', 'Status', 'Response'
            ])

def log_command(component, command, parameters=None, status='sent', response=None):
    """Log command to CSV file"""
    cmd_id = str(uuid.uuid4())[:8]
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    with open(LOG_FILE, 'a', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([
            timestamp,
            cmd_id,
            component,
            command,
            json.dumps(parameters) if parameters else '',
            status,
            json.dumps(response) if response else ''
        ])
    
    return cmd_id

@app.route('/api/status/<path:component>')
def get_status(component):
    """Get component status with dot notation support (e.g., sensors.dht22)"""
    try:
        # Split path and traverse the state dictionary
        parts = component.split('.')
        current = COMPONENT_STATES
        for part in parts:
            current = current[part]
        return jsonify(current)
    except KeyError:
        return jsonify({'error': 'Component not found'}), 404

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

def handle_command(component, command, params):
    global COMPONENT_STATES
    response = {'success': True, 'message': ''}
    
    # Simulate random failures (1% chance)
    import random
    if random.random() < 0.01:
        response['success'] = False
        response['message'] = 'Simulated random failure'
        return response
        
    # Add realistic delay
    import time
    time.sleep(random.uniform(0.05, 0.2))
    
    if component == '9dof_sensor':
        if command == 'init':
            COMPONENT_STATES['9dof_sensor']['status'] = 'online'
            response['message'] = '9DOF Sensor initialized'
        elif command == 'read':
            COMPONENT_STATES['9dof_sensor']['data'] = {
                'accel_x': 0.2, 'accel_y': 0.1, 'accel_z': 9.8,
                'gyro_x': 0.05, 'gyro_y': 0.03, 'gyro_z': 0.01
            }
            response['message'] = 'Data read from 9DOF Sensor'
    
    elif component == 'dht22_sensor':
        if command == 'read':
            COMPONENT_STATES['dht22_sensor']['status'] = 'online'
            COMPONENT_STATES['dht22_sensor']['temp'] = 25.3
            COMPONENT_STATES['dht22_sensor']['humid'] = 65.2
            response['message'] = 'Temperature and Humidity read'
        elif command == 'reset':
            COMPONENT_STATES['dht22_sensor']['status'] = 'online'
            response['message'] = 'DHT22 Sensor reset'
    
    elif component == 'motion_sensor':
        if command == 'enable':
            COMPONENT_STATES['motion_sensor']['status'] = 'online'
            response['message'] = 'Motion sensor enabled'
        elif command == 'disable':
            COMPONENT_STATES['motion_sensor']['status'] = 'offline'
            response['message'] = 'Motion sensor disabled'
        elif command == 'status':
            response['detected'] = COMPONENT_STATES['motion_sensor']['detected']
    
    elif component == 'esp32':
        if command == 'on':
            COMPONENT_STATES['esp32']['status'] = 'online'
            COMPONENT_STATES['esp32']['uptime'] = 120
            response['message'] = 'ESP32 powered on'
        elif command == 'off':
            COMPONENT_STATES['esp32']['status'] = 'offline'
            response['message'] = 'ESP32 powered off'
        elif command == 'status':
            response['uptime'] = COMPONENT_STATES['esp32']['uptime']
    
    elif component == 'servo_motor':
        angle_map = {'angle_0': 0, 'angle_90': 90, 'angle_180': 180}
        if command in angle_map:
            COMPONENT_STATES['servo_motor']['angle'] = angle_map[command]
            COMPONENT_STATES['servo_motor']['status'] = 'moving'
            response['message'] = f'Servo moved to {angle_map[command]}°'
    
    elif component == 'mg990s_motor':
        if command == 'forward':
            COMPONENT_STATES['mg990s_motor']['status'] = 'running'
            COMPONENT_STATES['mg990s_motor']['direction'] = 'forward'
            COMPONENT_STATES['mg990s_motor']['speed'] = 100
            response['message'] = 'MG990S Motor moving forward'
        elif command == 'reverse':
            COMPONENT_STATES['mg990s_motor']['status'] = 'running'
            COMPONENT_STATES['mg990s_motor']['direction'] = 'reverse'
            COMPONENT_STATES['mg990s_motor']['speed'] = 100
            response['message'] = 'MG990S Motor moving reverse'
        elif command == 'stop':
            COMPONENT_STATES['mg990s_motor']['status'] = 'stopped'
            COMPONENT_STATES['mg990s_motor']['direction'] = 'stop'
            COMPONENT_STATES['mg990s_motor']['speed'] = 0
            response['message'] = 'MG990S Motor stopped'
    
    elif component == 'screen':
        if command == 'on':
            COMPONENT_STATES['screen']['status'] = 'on'
            response['message'] = 'Screen turned on'
        elif command == 'off':
            COMPONENT_STATES['screen']['status'] = 'off'
            response['message'] = 'Screen turned off'
        elif command == 'display':
            COMPONENT_STATES['screen']['status'] = 'on'
            response['message'] = 'Message displayed on screen'
    
    elif component == 'r4_arduino':
        if command == 'on':
            COMPONENT_STATES['r4_arduino']['status'] = 'online'
            COMPONENT_STATES['r4_arduino']['memory'] = 85
            response['message'] = 'R4 Arduino powered on'
        elif command == 'off':
            COMPONENT_STATES['r4_arduino']['status'] = 'offline'
            response['message'] = 'R4 Arduino powered off'
        elif command == 'memory':
            COMPONENT_STATES['r4_arduino']['status'] = 'online'
            response['memory'] = COMPONENT_STATES['r4_arduino']['memory']
    
    elif component == 'leds':
        if command == 'on':
            COMPONENT_STATES['leds']['status'] = 'on'
            COMPONENT_STATES['leds']['brightness'] = 100
            response['message'] = 'LEDs turned on'
        elif command == 'off':
            COMPONENT_STATES['leds']['status'] = 'off'
            COMPONENT_STATES['leds']['brightness'] = 0
            response['message'] = 'LEDs turned off'
        elif command in ['red', 'green', 'blue']:
            COMPONENT_STATES['leds']['status'] = 'on'
            COMPONENT_STATES['leds']['color'] = command
            COMPONENT_STATES['leds']['brightness'] = 100
            response['message'] = f'LED color set to {command}'
    
    elif component == 'diodes':
        if command == 'forward':
            COMPONENT_STATES['diodes']['status'] = 'on'
            COMPONENT_STATES['diodes']['voltage'] = 0.7
            COMPONENT_STATES['diodes']['current'] = 15
            response['message'] = 'Diode forward biased'
        elif command == 'reverse':
            COMPONENT_STATES['diodes']['status'] = 'reverse_biased'
            COMPONENT_STATES['diodes']['voltage'] = 5.0
            COMPONENT_STATES['diodes']['current'] = 0
            response['message'] = 'Diode reverse biased'
        elif command == 'voltage':
            response['voltage'] = COMPONENT_STATES['diodes']['voltage']
            response['current'] = COMPONENT_STATES['diodes']['current']
    
    return response

@app.route('/api/status/<component>', methods=['GET'])
def get_status(component):
    """Get component status"""
    if component not in COMPONENT_STATES:
        return jsonify({'error': 'Component not found'}), 404
    
    log_command(component, 'status_check', status='success', 
                response=COMPONENT_STATES[component])
    return jsonify(COMPONENT_STATES[component])

@app.route('/api/command', methods=['POST', 'OPTIONS'])
def send_command():
    """Send command to component"""
    if request.method == 'OPTIONS':
        return '', 204
    
    data = request.get_json()
    component = data.get('component')
    command = data.get('command')
    
    if not component or not command:
        return jsonify({'error': 'Missing component or command'}), 400
    
    if component not in COMPONENT_STATES:
        return jsonify({'error': 'Component not found'}), 404
    
    # Simulate command execution
    response = simulate_command(component, command)
    
    # Log to CSV
    cmd_id = log_command(
        component, 
        command, 
        parameters={'command': command},
        status='executed' if response['success'] else 'failed',
        response=response
    )
    
    result = {
        'command_id': cmd_id,
        **COMPONENT_STATES[component],
        'response': response
    }
    
    return jsonify(result)

@app.route('/api/logs', methods=['GET'])
def get_logs():
    """Get command logs"""
    logs = []
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, 'r') as f:
            reader = csv.DictReader(f)
            logs = list(reader)
    
    return jsonify({'logs': logs, 'count': len(logs)})

@app.route('/api/logs/<component>', methods=['GET'])
def get_component_logs(component):
    """Get logs for specific component"""
    logs = []
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, 'r') as f:
            reader = csv.DictReader(f)
            logs = [row for row in reader if row['Component'] == component]
    
    return jsonify({'logs': logs, 'count': len(logs)})

@app.route('/api/reset', methods=['POST'])
def reset_all():
    """Reset all components to initial state"""
    global COMPONENT_STATES
    COMPONENT_STATES = {
        '9dof_sensor': {'status': 'offline', 'data': None},
        'dht22_sensor': {'status': 'offline', 'temp': None, 'humid': None},
        'motion_sensor': {'status': 'offline', 'detected': False},
        'esp32': {'status': 'offline', 'uptime': 0},
        'servo_motor': {'status': 'stopped', 'angle': 0},
        'mg990s_motor': {'status': 'stopped', 'speed': 0, 'direction': 'stop'},
        'screen': {'status': 'off', 'message': ''},
        'r4_arduino': {'status': 'offline', 'memory': 0},
        'leds': {'status': 'off', 'brightness': 0, 'color': 'red'},
        'diodes': {'status': 'off', 'voltage': 0, 'current': 0}
    }
    
    log_command('system', 'reset_all', status='success')
    return jsonify({'message': 'All components reset'})

def background_simulation():
    """Continuously update component states in the background"""
    import time
    import random
    import math
    from threading import Thread
    
    def run_simulation():
        while True:
            try:
                # Update sensor values
                current_time = time.time()
                
                # DHT22 temperature varies sinusoidally over 24 hours
                day_progress = (current_time % 86400) / 86400  # 24 hour cycle
                base_temp = 22 + 3 * math.sin(2 * math.pi * day_progress)  # 22°C ±3°C
                COMPONENT_STATES['dht22_sensor']['temp'] = round(base_temp + random.uniform(-0.5, 0.5), 1)
                COMPONENT_STATES['dht22_sensor']['humid'] = round(45 + random.uniform(-5, 5), 1)
                
                # 9DOF sensor simulates slight movement
                for axis in ['x', 'y', 'z']:
                    COMPONENT_STATES['9dof_sensor']['data'][axis] += random.uniform(-0.05, 0.05)
                    COMPONENT_STATES['9dof_sensor']['data'][axis] *= 0.95  # Damping
                
                # Motion sensor occasionally detects motion
                if random.random() < 0.1:  # 10% chance per update
                    COMPONENT_STATES['motion_sensor']['detected'] = not COMPONENT_STATES['motion_sensor']['detected']
                
                # Update ESP32 uptime
                COMPONENT_STATES['esp32']['uptime'] += 1
                
                # Servo motor gradually moves to target
                if 'target_angle' in COMPONENT_STATES['servo_motor']:
                    current = COMPONENT_STATES['servo_motor']['angle']
                    target = COMPONENT_STATES['servo_motor']['target_angle']
                    if current != target:
                        step = 5 if target > current else -5
                        COMPONENT_STATES['servo_motor']['angle'] += step
                        if abs(COMPONENT_STATES['servo_motor']['angle'] - target) < abs(step):
                            COMPONENT_STATES['servo_motor']['angle'] = target
                
                time.sleep(1)  # Update every second
            except Exception as e:
                print(f"Simulation error: {e}")
                time.sleep(1)
    
    simulator = Thread(target=run_simulation, daemon=True)
    simulator.start()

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