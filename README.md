\# Wi-Fi CSI Human Sensing



\### Camera-Free Human Activity Sensing Using ESP32 Wi-Fi Channel State Information



An experimental human-sensing project that uses Wi-Fi Channel State Information (CSI) captured by an ESP32 to monitor wireless signal variations and visualize them through a real-time web dashboard.



The project explores how changes in a wireless environment can be analyzed to investigate human movement without using a camera.



\## Project Overview



Wi-Fi signals change when objects or people interact with the surrounding environment. CSI provides information about the wireless channel that can be used to study these variations.



This project captures CSI data using an ESP32, processes signal measurements in Python, and displays live results through a futuristic dark-themed dashboard.



\## Key Features



\- ESP32-based Wi-Fi CSI data collection.

\- Live serial data acquisition.

\- Signal amplitude analysis.

\- Signal variation monitoring.

\- Adaptive baseline calculation.

\- Experimental activity fluctuation score.

\- Real-time web dashboard.

\- Live signal visualization.

\- Access dashboard from a phone connected to the same Wi-Fi network.



\## Hardware Requirements



\- ESP32 development board.

\- USB data cable.

\- Wi-Fi router.

\- Windows laptop or PC.



\## Software Requirements



\- ESP-IDF.

\- Python 3.

\- Flask.

\- PySerial.

\- Matplotlib.

\- Web browser.



\## Project Structure



```text

wifi-csi-human-sensing/

│

├── dashboard/

│   └── csi\_live\_dashboard.py

│

├── analysis/

│   └── csi\_window\_graph.py

│

├── results/

│   └── csi\_window\_comparison.png

│

├── docs/

│

├── screenshots/

│

├── README.md

├── requirements.txt

└── .gitignore

```



\## How It Works



1\. The ESP32 connects to a Wi-Fi router.

2\. The ESP32 receives Wi-Fi packets and extracts CSI information.

3\. CSI measurements are transmitted through the serial interface.

4\. Python reads and processes the incoming data.

5\. Signal amplitude and variation are calculated.

6\. An adaptive baseline is used to compare current signal variation with recent measurements.

7\. Flask serves a live dashboard that displays the results.



\## Dashboard



The dashboard displays:



\- Packets received.

\- Average signal amplitude.

\- Signal variation.

\- Adaptive baseline.

\- Activity fluctuation score.

\- Current signal state.

\- Live signal trend graph.



\## Running the Project



\### 1. Install dependencies



```bash

pip install -r requirements.txt

```



\### 2. Configure ESP32 firmware



Use Espressif's official ESP-CSI project and configure the CSI receiver example for your ESP32 and Wi-Fi network.



Official repository:



https://github.com/espressif/esp-csi



\### 3. Flash the ESP32



Build and flash the configured CSI receiver firmware using ESP-IDF.



\### 4. Connect ESP32



Connect the ESP32 to your computer through USB.



Make sure the correct serial port and baud rate are configured in the dashboard Python script.



Default baud rate used in this project: `921600`.



\### 5. Start the dashboard



```bash

python dashboard/csi\_live\_dashboard.py

```



\### 6. Open the dashboard



Open the local dashboard address displayed in the terminal.



To access it from a phone, connect the phone to the same Wi-Fi network and open the laptop's local IP address with port `5000`.



\## Important Limitations



This is an experimental Wi-Fi CSI signal-monitoring prototype.



Signal fluctuations can be caused by several factors, including:



\- Human movement.

\- Fans and moving objects.

\- Changes in device position.

\- Environmental interference.

\- Changes in wireless signal conditions.



The activity score is an experimental signal-fluctuation indicator. It is not a validated human-presence detector, activity classifier, or fall-detection system.



Further data collection, calibration, and testing are required before reliable human activity recognition can be claimed.



\## Future Improvements



\- Improve human presence classification.

\- Collect larger labelled CSI datasets.

\- Develop machine-learning-based activity recognition.

\- Investigate fall-detection feasibility.

\- Add event notifications.

\- Improve robustness across different rooms and environments.



\## Project Goal



To explore the potential of Wi-Fi Channel State Information for camera-free environmental sensing using affordable embedded hardware and real-time signal processing.



\---



\*\*Project Status:\*\* Experimental prototype



\*\*Technologies:\*\* ESP32 | ESP-IDF | Python | Flask | Wi-Fi CSI | Matplotlib



