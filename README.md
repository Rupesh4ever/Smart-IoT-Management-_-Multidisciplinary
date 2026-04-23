# Smart-IoT-Management-_-Multidisciplinary

System Overview
The project was designed as a Smart Home Automation prototype. It allowed a user to trigger commands via a GUI (and theoretically voice prompts) which were then transmitted over a local network to control physical hardware.
1. The Control Hub (Python & Tkinter)
  The "brain" of the operation was a Python-based dashboard. We used the Tkinter library to build a functional, lightweight GUI.

  Networking: The core of the communication relied on Socket Programming. The Python script acted as a client, sending encoded strings (like "LED_ON" or "LED_OFF")   over TCP/IP to the ESP32’s IP address.

  Logic: The script handled the mapping of user inputs to specific socket commands, ensuring that the hardware responded instantly to the software toggle.

2. The Hardware (ESP32)
The ESP32 was chosen for its integrated Wi-Fi capabilities and dual-core processing, making it perfect for an IoT node.

Station Mode: We configured the ESP32 to connect to your local Wi-Fi network so it could receive an IP address.

The Server: We ran a simple Web Server or TCP Server directly on the ESP32 using the WiFi.h library. It was programmed to "listen" on a specific port (usually 80 or 8080) for incoming data packets.

3. Implementation & Connectivity
The connection process followed a specific handshake:

IP Synchronization: Once the ESP32 connected to the Wi-Fi, it printed its local IP address to the Serial Monitor.

Socket Binding: In the Python code, we entered that specific IP address to establish a link.

Command Execution: * When a button was pressed in the dashboard, the Python script sent a packet.

The ESP32 parsed the string using server.available() and client.readStringUntil().

Based on the string received, we used digitalWrite() to flip the state of the GPIO pins, which were connected to LEDs or relays representing the "management" side of the system.


Key Components:
1. Hardware
Microcontroller: ESP32 (NodeMCU or DevKit V1)

Peripherals: 5V Relay Module or LEDs (for load simulation)

Power Supply: Micro-USB cable or 3.7V Li-ion battery

Connectivity: Local Wi-Fi Network (2.4GHz)

2. Software Stack
Programming Language: Python 3.x

GUI Framework: Tkinter (for the management dashboard)

Communication Protocol: TCP/IP Socket Programming

IDE: Arduino IDE (for ESP32 C++ firmware) and VS Code/PyCharm (for Python logic)

3. Network Configuration
Mode: ESP32 in Station Mode (STA)

Role: ESP32 acts as the Server; Python Dashboard acts as the Client

Data Format: Plaintext command strings (e.g., "TURN_ON", "TURN_OFF")

4. System Architecture
Frontend: Python script capturing voice/button inputs

Middleware: Socket layer transmitting data packets over the local IP

Backend: ESP32 firmware parsing strings and triggering GPIO pins

Execution: digitalWrite(GPIO_PIN, HIGH/LOW) to control the physical state
