# Vehicle Management System

This project is a computer-vision based vehicle management and lane-control system for the Gwalior Fort. It detects and tracks vehicles from two camera feeds (upstream and downstream), monitors movement across virtual boundary lines, and decides traffic-light state logic in real time. The Python app communicates these decisions to an Arduino over serial so physical LEDs/signals can be controlled. If a vehicle crosses during a red state, the frame is cropped and saved as evidence in the `jumper_image/` folder.

## Logic of the system

![Logic for the system](./images/Logic.png)

## Installation

### 1) Clone the project
```bash
git clone <your-repo-url>
cd "Vehicle Management System"
```

### 2) Create and activate a virtual environment
#### Windows (PowerShell)
```powershell
python -m venv env
.\env\Scripts\Activate.ps1
```

### 3) Install dependencies
```bash
pip install -r requirements.txt
```

### 4) Hardware and model setup
- Connect your Arduino and upload the sketch from `ardunio_led/ardunio_led.ino`.
- Ensure YOLO weight files are present in `yolo_weights/` (for example `yolov8l.pt` and `yolov8n.pt`).
- Update camera indices in `main.py` if needed (`cv2.VideoCapture(2)` and `cv2.VideoCapture(1)`).

## Run

### Main system
```bash
python main.py
```

### Utility scripts
- Check available serial ports:
```bash
python port_check.py
```
- Test detection pipeline with a single camera:
```bash
python test.py
```

## Technologies Used

- **Python 3**
- **OpenCV (`opencv-python`)** for video capture and image processing
- **Ultralytics YOLOv8** for vehicle detection and tracking
- **cvzone** for serial module integration utilities
- **PySerial** for Arduino serial communication
- **PyTorch / TorchVision** as deep learning backend
- **NumPy, SciPy, Matplotlib, Pillow** for scientific/image utilities
- **Arduino** for hardware traffic LED signaling

## Project Structure (key files)

- `main.py` – multi-camera detection/tracking + signal decision logic
- `test.py` – quick YOLO camera test
- `port_check.py` – serial port discovery helper
- `requirements.txt` – Python dependencies
- `ardunio_led/ardunio_led.ino` – Arduino LED control sketch
- `yolo_weights/` – YOLO model files
