import cv2
from ultralytics import YOLO


class EmergencyDetector:
    """
    EmergencyDetector:
    - Loads trained YOLOv8 model (ambulance detection)
    - Detects ambulance in real-time video
    - Assigns detected ambulance to Road A/B/C/D based on position
    """

    def __init__(self, model_path="model/emergency_yolov8.pt", conf_threshold=0.25):
        self.model = YOLO(model_path)
        self.conf_threshold = conf_threshold

        # If your dataset is only ambulance, model.names will have only "ambulance"
        # We will treat any detection from the model as an emergency vehicle.
        self.emergency_classes = ["ambulance"]

    def detect(self, frame):
        """
        Runs YOLO model detection on frame.

        Returns:
        detections: list of dict with:
        - label
        - confidence
        - bbox
        - center
        """

        results = self.model(frame, verbose=False)

        detections = []

        for r in results:
            for box in r.boxes:
                conf = float(box.conf[0])
                cls = int(box.cls[0])
                label = self.model.names[cls]

                if conf < self.conf_threshold:
                    continue

                x1, y1, x2, y2 = box.xyxy[0].tolist()
                cx = int((x1 + x2) / 2)
                cy = int((y1 + y2) / 2)

                detections.append({
                    "label": label,
                    "confidence": round(conf, 2),
                    "bbox": (int(x1), int(y1), int(x2), int(y2)),
                    "center": (cx, cy)
                })

        return detections

    def classify_emergency(self, detection):
        """
        Checks whether detected object is an emergency vehicle.

        Since we trained specifically for ambulance dataset,
        any "ambulance" label is treated as emergency.

        Returns:
        - "Ambulance" if detected
        - None otherwise
        """

        label = detection["label"].lower()

        if label in self.emergency_classes:
            return "Ambulance"

        return None

    def assign_road(self, frame_shape, center):
        """
        Splits the junction into 4 quadrants.
        """

        h, w, _ = frame_shape
        cx, cy = center

        if cx < w / 2 and cy < h / 2:
            return "Road A"
        elif cx >= w / 2 and cy < h / 2:
            return "Road B"
        elif cx < w / 2 and cy >= h / 2:
            return "Road C"
        else:
            return "Road D"

    def draw_boxes(self, frame, detections):
        """
        Draw bounding boxes + confidence label on the frame.
        """

        for det in detections:
            x1, y1, x2, y2 = det["bbox"]
            label = det["label"]
            conf = det["confidence"]

            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(
                frame,
                f"{label.upper()} {conf}",
                (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2
            )

        return frame
