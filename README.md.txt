# AI-Based Emergency Vehicle Detection & Intelligent Traffic Signal Priority System

## Project Overview
This project detects emergency vehicles such as Ambulance, Fire Truck, and Police vehicles using YOLOv8 and provides intelligent traffic signal priority at a junction.

The system automatically switches the traffic signal to GREEN for the road where the emergency vehicle is detected and restores normal operation after the vehicle passes.

## Technologies Used
- Python
- YOLOv8 (Ultralytics)
- OpenCV
- Streamlit Dashboard

## Folder Structure
- dashboard/ : Streamlit UI code
- detection/ : YOLO detection logic
- signal_control/ : traffic signal priority logic
- utils/ : logging utilities
- videos/ : input video file
- logs/ : stores output logs

## How to Run the Project

### Step 1: Install Requirements
Open terminal in project folder and run:

```bash
pip install -r requirements.txt
