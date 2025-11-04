import React, { useState, useEffect } from "react";
import {
  AlertCircle,
  Power,
  Activity,
  Thermometer,
  Wind,
  Radio,
  Zap,
  Rotate3D,
  RefreshCw,
  Lightbulb,
  CircleDot,
  Cpu,
} from "lucide-react";

const Dashboard = () => {
  const [components, setComponents] = useState({
    "9dof_sensor": { status: "offline", data: null, lastUpdate: null },
    dht22_sensor: {
      status: "offline",
      temp: null,
      humid: null,
      lastUpdate: null,
    },
    motion_sensor: { status: "offline", detected: false, lastUpdate: null },
    esp32: { status: "offline", uptime: null, lastUpdate: null },
    servo_motor: { status: "stopped", angle: 0, lastUpdate: null },
    mg990s_motor: {
      status: "stopped",
      speed: 0,
      direction: "stop",
      lastUpdate: null,
    },
    screen: { status: "off", message: "", lastUpdate: null },
    r4_arduino: { status: "offline", memory: null, lastUpdate: null },
    leds: { status: "off", brightness: 0, color: "red", lastUpdate: null },
    diodes: { status: "off", voltage: 0, current: 0, lastUpdate: null },
  });

  const [loading, setLoading] = useState({});
  const [error, setError] = useState(null);
  const API_URL = "http://localhost:5000/api";

  const fetchComponentStatus = async (componentName) => {
    try {
      const response = await fetch(`${API_URL}/status/${componentName}`);
      if (response.ok) {
        const data = await response.json();
        setComponents((prev) => ({
          ...prev,
          [componentName]: {
            ...data,
            lastUpdate: new Date().toLocaleTimeString(),
          },
        }));
        setError(null);
      }
    } catch (err) {
      setError(`Failed to fetch ${componentName} status`);
    }
  };

  const sendCommand = async (componentName, command) => {
    setLoading((prev) => ({ ...prev, [componentName]: true }));
    try {
      const response = await fetch(`${API_URL}/command`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ component: componentName, command }),
      });

      if (response.ok) {
        const data = await response.json();
        setComponents((prev) => ({
          ...prev,
          [componentName]: {
            ...data,
            lastUpdate: new Date().toLocaleTimeString(),
          },
        }));
        setError(null);
      } else {
        setError("Command failed");
      }
    } catch (err) {
      setError(`Failed to send command to ${componentName}`);
    } finally {
      setLoading((prev) => ({ ...prev, [componentName]: false }));
    }
  };

  useEffect(() => {
    Object.keys(components).forEach((comp) => fetchComponentStatus(comp));
    const interval = setInterval(() => {
      Object.keys(components).forEach((comp) => fetchComponentStatus(comp));
    }, 5000);
    return () => clearInterval(interval);
  }, []);

  const ComponentCard = ({ name, icon: Icon, controls }) => {
    const comp = components[name];
    const isLoading = loading[name];

    return (
      <div className="bg-white rounded-lg shadow-md p-6 border-l-4 border-blue-500">
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center gap-3">
            <Icon className="w-6 h-6 text-blue-600" />
            <h3 className="text-lg font-semibold capitalize">
              {name.replace(/_/g, " ")}
            </h3>
          </div>
          <span
            className={`px-3 py-1 rounded-full text-sm font-medium ${
              comp.status === "online" || comp.status === "on"
                ? "bg-green-100 text-green-800"
                : comp.status === "offline"
                ? "bg-red-100 text-red-800"
                : "bg-yellow-100 text-yellow-800"
            }`}
          >
            {comp.status}
          </span>
        </div>

        {comp.lastUpdate && (
          <p className="text-xs text-gray-500 mb-3">
            Updated: {comp.lastUpdate}
          </p>
        )}

        {comp.temp !== null && comp.temp !== undefined && (
          <div className="mb-3">
            <p className="text-sm font-medium">
              Temp: <span className="text-red-600">{comp.temp}°C</span>
            </p>
            <p className="text-sm font-medium">
              Humidity: <span className="text-blue-600">{comp.humid}%</span>
            </p>
          </div>
        )}

        {comp.detected !== undefined && (
          <p className="text-sm mb-3">
            Motion:{" "}
            <span
              className={
                comp.detected ? "text-red-600 font-bold" : "text-gray-600"
              }
            >
              {comp.detected ? "DETECTED" : "None"}
            </span>
          </p>
        )}

        {comp.angle !== undefined && (
          <p className="text-sm mb-3">
            Angle: <span className="font-bold">{comp.angle}°</span>
          </p>
        )}

        {comp.speed !== undefined && (
          <div className="mb-3">
            <p className="text-sm">
              Speed: <span className="font-bold">{comp.speed}</span>
            </p>
            <p className="text-sm">
              Direction:{" "}
              <span className="font-bold capitalize">{comp.direction}</span>
            </p>
          </div>
        )}

        {comp.brightness !== undefined && (
          <div className="mb-3">
            <p className="text-sm">
              Brightness: <span className="font-bold">{comp.brightness}%</span>
            </p>
            <p className="text-sm">
              Color: <span className="font-bold capitalize">{comp.color}</span>
            </p>
          </div>
        )}

        {comp.voltage !== undefined && (
          <div className="mb-3">
            <p className="text-sm">
              Voltage: <span className="font-bold">{comp.voltage}V</span>
            </p>
            <p className="text-sm">
              Current: <span className="font-bold">{comp.current}mA</span>
            </p>
          </div>
        )}

        {comp.memory !== null && comp.memory !== undefined && (
          <p className="text-sm mb-3">
            Memory: <span className="font-bold">{comp.memory}%</span>
          </p>
        )}

        <div className="flex gap-2 flex-wrap">
          {controls.map((ctrl, idx) => (
            <button
              key={idx}
              onClick={() => sendCommand(name, ctrl.cmd)}
              disabled={isLoading}
              className="px-3 py-2 bg-blue-600 text-white text-sm rounded hover:bg-blue-700 disabled:bg-gray-400 transition"
            >
              {isLoading ? (
                <RefreshCw className="w-4 h-4 inline animate-spin" />
              ) : (
                ctrl.label
              )}
            </button>
          ))}
        </div>
      </div>
    );
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 to-slate-800 p-8">
      <div className="max-w-6xl mx-auto">
        <div className="mb-8">
          <h1 className="text-4xl font-bold text-white mb-2">
            IoT Control Dashboard
          </h1>
          <p className="text-gray-400">
            Manage and monitor all connected sensors and actuators
          </p>
        </div>

        {error && (
          <div className="mb-6 bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded flex items-center gap-2">
            <AlertCircle className="w-5 h-5" />
            {error}
          </div>
        )}

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          <ComponentCard
            name="9dof_sensor"
            icon={Radio}
            controls={[
              { label: "Initialize", cmd: "init" },
              { label: "Read Data", cmd: "read" },
            ]}
          />

          <ComponentCard
            name="dht22_sensor"
            icon={Thermometer}
            controls={[
              { label: "Read Temp/Humidity", cmd: "read" },
              { label: "Reset", cmd: "reset" },
            ]}
          />

          <ComponentCard
            name="motion_sensor"
            icon={Activity}
            controls={[
              { label: "Enable", cmd: "enable" },
              { label: "Disable", cmd: "disable" },
              { label: "Check Status", cmd: "status" },
            ]}
          />

          <ComponentCard
            name="esp32"
            icon={Zap}
            controls={[
              { label: "Power On", cmd: "on" },
              { label: "Power Off", cmd: "off" },
              { label: "Check Status", cmd: "status" },
            ]}
          />

          <ComponentCard
            name="servo_motor"
            icon={Rotate3D}
            controls={[
              { label: "Move 0°", cmd: "angle_0" },
              { label: "Move 90°", cmd: "angle_90" },
              { label: "Move 180°", cmd: "angle_180" },
            ]}
          />

          <ComponentCard
            name="mg990s_motor"
            icon={Wind}
            controls={[
              { label: "Forward", cmd: "forward" },
              { label: "Reverse", cmd: "reverse" },
              { label: "Stop", cmd: "stop" },
            ]}
          />

          <ComponentCard
            name="screen"
            icon={Power}
            controls={[
              { label: "Turn On", cmd: "on" },
              { label: "Turn Off", cmd: "off" },
              { label: "Display Message", cmd: "display" },
            ]}
          />

          <ComponentCard
            name="r4_arduino"
            icon={Cpu}
            controls={[
              { label: "Power On", cmd: "on" },
              { label: "Power Off", cmd: "off" },
              { label: "Check Memory", cmd: "memory" },
            ]}
          />

          <ComponentCard
            name="leds"
            icon={Lightbulb}
            controls={[
              { label: "Turn On", cmd: "on" },
              { label: "Turn Off", cmd: "off" },
              { label: "Red", cmd: "red" },
              { label: "Green", cmd: "green" },
              { label: "Blue", cmd: "blue" },
            ]}
          />

          <ComponentCard
            name="diodes"
            icon={CircleDot}
            controls={[
              { label: "Forward Bias", cmd: "forward" },
              { label: "Reverse Bias", cmd: "reverse" },
              { label: "Check Voltage", cmd: "voltage" },
            ]}
          />
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
