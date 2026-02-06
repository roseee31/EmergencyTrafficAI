import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
import cv2
import time
import pandas as pd

from detection.detector import EmergencyDetector
from signal_control.signal_manager import SignalManager
from utils.logger import EventLogger

st.set_page_config(page_title="Emergency Traffic System", layout="wide")


# ------------------ SESSION STATE ------------------
if "running" not in st.session_state:
    st.session_state.running = False

if "mode" not in st.session_state:
    st.session_state.mode = "Video File"

if "video_path" not in st.session_state:
    st.session_state.video_path = "videos/sample.mp4"

if "last_detect_time" not in st.session_state:
    st.session_state.last_detect_time = 0

if "last_emergency_seen" not in st.session_state:
    st.session_state.last_emergency_seen = 0

if "last_emergency_data" not in st.session_state:
    st.session_state.last_emergency_data = []


# ------------------ OBJECTS ------------------
detector = EmergencyDetector(model_path="model/emergency_yolov8.pt", conf_threshold=0.25)
signal_manager = SignalManager(green_duration=8)
logger = EventLogger()


# ------------------ UI HEADER ------------------
st.title("🚦 AI Emergency Vehicle Detection & Traffic Signal Priority System")

col1, col2, col3 = st.columns(3)

with col1:
    st.session_state.mode = st.selectbox("Input Mode", ["Webcam", "Video File"])

with col2:
    if st.session_state.mode == "Video File":
        st.session_state.video_path = st.text_input("Video Path", st.session_state.video_path)

with col3:
    green_time = st.slider("Green Signal Duration (sec)", 5, 20, 8)
    signal_manager.green_duration = green_time


btn1, btn2, btn3 = st.columns(3)

with btn1:
    if st.button("▶ Start System"):
        st.session_state.running = True
        logger.log("SYSTEM", action="Started")

with btn2:
    if st.button("⏹ Stop System"):
        st.session_state.running = False
        logger.log("SYSTEM", action="Stopped")

with btn3:
    if st.button("🔄 Restore Normal"):
        signal_manager.restore_normal()
        logger.log("SIGNAL", action="Restored Normal")


st.divider()


# ------------------ DASHBOARD LAYOUT ------------------
left, right = st.columns([2, 1])

video_placeholder = left.empty()

right.subheader("🚑 Detection Status")
det_placeholder = right.empty()

right.subheader("⚡ Priority Decision")
priority_placeholder = right.empty()

right.subheader("🚦 Signal Status")
signal_placeholder = right.empty()

right.subheader("📜 Recent Logs")
log_placeholder = right.empty()


# ------------------ VIDEO CAPTURE ------------------
if st.session_state.mode == "Webcam":
    cap = cv2.VideoCapture(0)
else:
    cap = cv2.VideoCapture(st.session_state.video_path)


# ------------------ MAIN LOOP ------------------
if st.session_state.running:

    while st.session_state.running:
        ret, frame = cap.read()

        if not ret:
            st.warning("Video ended or cannot read frame.")
            break

        detections = detector.detect(frame)

        emergency_list = []

        # Avoid adding same detection repeatedly (spam fix)
        current_time = time.time()
        allow_add = (current_time - st.session_state.last_detect_time) > 3

        for det in detections:
            emergency_type = detector.classify_emergency(det)

            if emergency_type:
                road = detector.assign_road(frame.shape, det["center"])
                emergency_list.append((road, emergency_type, det["confidence"]))

                if allow_add:
                    signal_manager.add_emergency(road, emergency_type)
                    logger.log("DETECTION", vehicle_type=emergency_type, road=road, action="Added to Queue")
                    st.session_state.last_detect_time = current_time

        # Update traffic signal system
        signal_manager.update()

        # Draw bounding boxes
        frame = detector.draw_boxes(frame, detections)

        # Draw 4-road junction split lines
        h, w, _ = frame.shape
        cv2.line(frame, (int(w / 2), 0), (int(w / 2), h), (255, 0, 0), 2)
        cv2.line(frame, (0, int(h / 2)), (w, int(h / 2)), (255, 0, 0), 2)

        # Convert BGR to RGB for streamlit
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Show video
        video_placeholder.image(frame_rgb, channels="RGB", use_container_width=True)

        # ------------------ DETECTION PANEL (HOLD 5 SEC) ------------------
        if emergency_list:
            st.session_state.last_emergency_seen = time.time()
            st.session_state.last_emergency_data = emergency_list

        if time.time() - st.session_state.last_emergency_seen <= 5:
            df = pd.DataFrame(
                st.session_state.last_emergency_data,
                columns=["Road", "Emergency Type", "Confidence"]
            )
            det_placeholder.dataframe(df, use_container_width=True)
        else:
            det_placeholder.info("No Ambulance Detected")

        # ------------------ PRIORITY PANEL ------------------
        if signal_manager.current_priority:
            current = signal_manager.current_priority
            priority_placeholder.success(
                f"GREEN Activated for {current['road']} ({current['type']})"
            )
        else:
            priority_placeholder.warning("Normal Mode (No Emergency Priority)")

        # ------------------ SIGNAL STATUS PANEL ------------------
        signals = signal_manager.get_status()
        signal_df = pd.DataFrame(signals.items(), columns=["Road", "Signal"])
        signal_placeholder.table(signal_df)

        # ------------------ LOGS PANEL ------------------
        try:
            logs_df = pd.read_csv("logs/events.csv").tail(8)
            log_placeholder.dataframe(logs_df, use_container_width=True)
        except:
            log_placeholder.info("No logs available yet.")

        time.sleep(0.1)

    cap.release()

else:
    st.info("Click **Start System** to begin detection.")
