import requests
import subprocess
import serial
import time
import trimesh

# Step 1: Download the STL model of Michelangelo's Pietà
# Source: Wikimedia Commons (CC-BY-SA 4.0 license)
stl_url = "https://upload.wikimedia.org/wikipedia/commons/7/77/Scan_the_World_-_Piet%C3%A0_%28Michelangelo%29.stl"
stl_filename = "pieta.stl"

print("Downloading STL model...")
response = requests.get(stl_url, headers={"User-Agent": "Mozilla/5.0"})
with open(stl_filename, 'wb') as f:
    f.write(response.content)
print(f"Downloaded {stl_filename} (size: {len(response.content) / (1024 * 1024):.2f} MB)")

# Step 2: Visualize the STL in 3D
# Requires: pip install trimesh (pyglet for interactive viewer)
print("Opening 3D visualization (close the window to continue)...")
mesh = trimesh.load(stl_filename)
mesh.show()

# Step 3: Slice the STL to G-code using CuraEngine
# Assumptions:
# - Cura is installed, and CuraEngine is in your PATH (or provide full path)
# - You have a settings JSON file (export from Cura: File > Export Profile > .curaprofile, then convert to JSON if needed)
# - For simplicity, replace 'path/to/settings.json' with your actual file
# Example: Basic command to slice

settings_json = "path/to/your_printer_settings.json"  # REPLACE THIS
gcode_filename = "pieta.gcode"

print("Slicing STL to G-code...")
try:
    subprocess.run([
        "CuraEngine",  # Or full path, e.g., "/Applications/Ultimaker Cura.app/Contents/MacOS/CuraEngine"
        "slice",
        "-j", settings_json,
        "-l", stl_filename,
        "-o", gcode_filename
    ], check=True)
    print(f"Sliced to {gcode_filename}")
except subprocess.CalledProcessError as e:
    print(f"Error slicing: {e}")
    exit(1)

# Step 4: Send G-code to the 3D printer
# Assumptions:
# - Printer connected via USB (find port: Windows COM3, Linux /dev/ttyUSB0, Mac /dev/cu.usbserial-*)
# - Baud rate: Common is 115200 or 250000 (check your printer firmware, e.g., Marlin)
# - Install pyserial if needed: pip install pyserial

port = "/dev/ttyUSB0"  # REPLACE WITH YOUR PRINTER'S SERIAL PORT
baudrate = 115200  # REPLACE IF DIFFERENT

print("Connecting to printer...")
try:
    ser = serial.Serial(port, baudrate, timeout=2)
    time.sleep(2)  # Wait for connection to establish
except serial.SerialException as e:
    print(f"Error connecting: {e}")
    exit(1)

print("Sending G-code...")
with open(gcode_filename, 'r') as gcode_file:
    for line in gcode_file:
        line = line.strip()
        if line and not line.startswith(';'):  # Skip comments
            ser.write((line + '\n').encode())
            # Wait for acknowledgment (simple, assumes 'ok' response)
            response = ser.readline().decode().strip()
            while 'ok' not in response and response:
                response = ser.readline().decode().strip()
            print(f"Sent: {line} | Response: {response}")

ser.close()
print("Printing complete!")
