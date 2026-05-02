from flask import Flask, render_template, Response, request, redirect, url_for, jsonify
import cv2, time, numpy as np, sys
from sort import *
from ultralytics import YOLO

app = Flask(__name__)

# Calibration
pixel_distance = 180
real_distance = 10
pixel_to_meter = real_distance / pixel_distance

tracker = Sort(max_age=30)
model = YOLO("yolov8n.pt")

# Load class names
classnames = []
with open("classes.txt", "r") as f:
    classnames = f.read().splitlines()

video_path = None
tracking_active = False
logs = []
vehicle_ids = set()
high_speed_ids = set()
last_frame = None

# Logging helpers
logged_vehicle_ids = set()
high_speed_logged_ids = set()

# Speed threshold (km/h)
speed_threshold = 60


def generate_frames():
    global video_path, tracking_active, tracker, logs, vehicle_ids, high_speed_ids, last_frame
    cap = cv2.VideoCapture(video_path)
    prev_positions = {}

    while cap.isOpened():
        if not tracking_active:
            if last_frame is not None:
                ret, buffer = cv2.imencode(".jpg", last_frame)
                frame = buffer.tobytes()
                yield (b"--frame\r\n"
                       b"Content-Type: image/jpeg\r\n\r\n" + frame + b"\r\n")
            time.sleep(0.1)
            continue

        ret, frame = cap.read()
        if not ret:
            logs.append("End of video or error reading frame")
            break

        frame = cv2.resize(frame, (800, 450))
        detections = np.empty((0, 5))
        results = model(frame, stream=True)

        detected_classes = []
        for info in results:
            boxes = info.boxes
            for box in boxes:
                x1, y1, x2, y2 = box.xyxy[0]
                conf = box.conf[0]
                classindex = box.cls[0]
                object_detected = classnames[int(classindex)]
                detected_classes.append(object_detected)

                if object_detected in ["car", "truck", "bus"] and conf > 0.4:
                    x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
                    new_det = np.array([x1, y1, x2, y2, conf])
                    detections = np.vstack((detections, new_det))

        track_result = tracker.update(detections)

        for i, result in enumerate(track_result):
            x1, y1, x2, y2, obj_id = map(int, result)
            vehicle_ids.add(obj_id)

            # ✅ Log new vehicle only once
            if obj_id not in logged_vehicle_ids:
                logs.append(f"New vehicle detected: ID {obj_id}")
                logged_vehicle_ids.add(obj_id)

            center_x = (x1 + x2) // 2
            center_y = (y1 + y2) // 2
            current_time = time.time()

            if obj_id in prev_positions:
                prev_x, prev_y, prev_time = prev_positions[obj_id]
                dt = current_time - prev_time
                distance_pixels = np.sqrt((center_x - prev_x) ** 2 + (center_y - prev_y) ** 2)
                speed_kmph = (distance_pixels * pixel_to_meter) / dt * 3.6
            else:
                speed_kmph = 0

            prev_positions[obj_id] = (center_x, center_y, current_time)

            if speed_kmph > speed_threshold:
                color = (0, 0, 255)  # red
                high_speed_ids.add(obj_id)

                # ✅ Log high speed only once
                if obj_id not in high_speed_logged_ids:
                    logs.append(f"High Speed! Vehicle ID {obj_id} exceeded {speed_threshold} km/h")
                    high_speed_logged_ids.add(obj_id)
            else:
                color = (0, 255, 0)  # green

            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            cv2.putText(frame, f"ID:{obj_id} Speed:{speed_kmph:.1f} km/h",
                        (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                        (255, 255, 255), 2)

        last_frame = frame.copy()

        ret, buffer = cv2.imencode(".jpg", frame)
        frame = buffer.tobytes()
        yield (b"--frame\r\n"
               b"Content-Type: image/jpeg\r\n\r\n" + frame + b"\r\n")

    cap.release()


@app.route("/")
def index():
    return render_template("index.html", logs=logs)


@app.route("/stats")
def stats():
    return jsonify({
        "vehicle_count": len(vehicle_ids),
        "high_speed_count": len(high_speed_ids)
    })


@app.route("/load", methods=["POST"])
def load_video():
    global video_path, tracking_active, vehicle_ids, high_speed_ids, logged_vehicle_ids, high_speed_logged_ids
    file = request.files["video"]
    if file:
        video_path = "uploaded_video.mp4"
        file.save(video_path)
        tracking_active = False
        vehicle_ids.clear()
        high_speed_ids.clear()
        logged_vehicle_ids.clear()
        high_speed_logged_ids.clear()
        logs.append(f"Video loaded: {video_path}")
    return redirect(url_for("index"))


@app.route("/start")
def start():
    global tracking_active
    if video_path:
        tracking_active = True
        logs.append("Tracking started")
    return redirect(url_for("index"))


@app.route("/stop")
def stop():
    global tracking_active
    tracking_active = False
    logs.append("Tracking paused by user")
    return redirect(url_for("index"))


@app.route("/video_feed")
def video_feed():
    if video_path:
        return Response(generate_frames(), mimetype="multipart/x-mixed-replace; boundary=frame")
    else:
        return Response(b"", mimetype="multipart/x-mixed-replace; boundary=frame")


@app.route("/exit")
def exit_app():
    logs.append("Application exited")
    sys.exit(0)


if __name__ == "__main__":
    app.run(debug=True)
