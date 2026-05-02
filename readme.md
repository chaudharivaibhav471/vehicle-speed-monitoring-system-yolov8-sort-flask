# 🚗 Vehicle Speed Monitoring System

A computer vision project that uses **YOLOv8 (You Only Look Once)** object detection and **SORT (Simple Online and Realtime Tracking)** to detect, track, and measure vehicle speeds from video footage. The system provides a modern **Flask-based web interface** for uploading videos, starting/stopping tracking, viewing logs, and monitoring vehicle counts in real time.

---

## 📖 Project Overview

Traffic monitoring and speed detection are critical for road safety and traffic management. This project leverages **deep learning (YOLOv8)** and **tracking algorithms (SORT)** to:

- Detect vehicles (cars, trucks, buses) in video footage.
- Track each vehicle across frames using unique IDs.
- Estimate vehicle speed based on calibrated pixel-to-meter conversion.
- Highlight vehicles exceeding a speed threshold in **red bounding boxes**.
- Maintain live counts of:
  - **Total vehicles passed**
  - **High-speed vehicles detected**
- Provide a clean, interactive **web dashboard** built with Flask.

---

## 🛠 Workflow

### 1. **Video Input**
- User uploads a video file via the Flask UI.
- The video is loaded but does not start automatically.
- Tracking begins only when the user clicks **Start Tracking**.

### 2. **Detection**
- YOLOv8 detects vehicles frame by frame.
- Only relevant classes (`car`, `truck`, `bus`) are considered.

### 3. **Tracking**
- SORT assigns a unique ID to each detected vehicle.
- IDs ensure consistent tracking across frames.

### 4. **Speed Calculation**
- Vehicle displacement across frames is measured in pixels.
- Using calibration (`pixel_distance` vs `real_distance`), displacement is converted into meters.
- Speed is calculated as:
  

\[
  \text{Speed (km/h)} = \frac{\text{Pixel Distance} \times \text{Pixel-to-Meter Factor}}{\Delta t} \times 3.6
  \]



### 5. **Threshold Detection**
- Vehicles exceeding the speed threshold (default: **60 km/h**) are:
  - Highlighted with **red bounding boxes**.
  - Counted in the **High-Speed Vehicles** metric.
  - Logged once as a high-speed event.

### 6. **Logging**
- Logs are simplified to avoid spam:
  - **New vehicle detected** → logged once per vehicle.
  - **High-speed event** → logged once per vehicle when it first exceeds the threshold.
- Logs are viewable in the UI via the **View Logs** button.

### 7. **Web Interface**
- Built with **Flask + Bootstrap**.
- UI layout:
  - Title at the top.
  - Video display in the center.
  - Vehicle counts below the video.
  - Buttons row:
    - **Load Video**
    - **Start Tracking**
    - **Stop Tracking**
    - **View Logs**
    - **Exit**
  - Logs panel toggled by button.

### 8. **Live Updates**
- Vehicle counts update dynamically using AJAX polling from a `/stats` endpoint.
- Ensures real-time feedback without page reloads.

---

## 📂 Project Structure

project/
│── app.py              # Flask backend
│── templates/
│   └── index.html      # Web UI
│── static/             # (optional) CSS/JS assets
│── classes.txt         # YOLO class names
│── uploaded_video.mp4  # Sample video (after upload)



---

## 🚀 How to Run

1. Clone the repository:
   ```bash
   git clone <your-repo-url>
   cd project

2. Install dependencies:

    pip install flask opencv-python ultralytics numpy

3. Run the Flask app:
    python app.py

4. Open your browser at: 
    http://127.0.0.1:5000
    

5. Workflow:

    Click Load Video → select a video file.

    Click Start Tracking → begin detection and speed monitoring.

    Click Stop Tracking → pause video (last frame remains visible).

    Click View Logs → see detection and high-speed events.

    Click Exit → stop the application


📊 Features
✅ Vehicle detection with YOLOv8

✅ Real-time tracking with SORT

✅ Speed estimation using calibration

✅ High-speed detection with red bounding boxes

✅ Live vehicle and high-speed counts

✅ Simplified, meaningful logs

✅ Flask web dashboard with clean UI


👨‍💻 Author Information
Name: Vaibhav Chaudhari 
Email: chaudharivaibhav471@gmail.com
LinkedIn: www.linkedin.com/in/vaibhav-chaudhari1
GitHub: https://github.com/chaudharivaibhav471?tab=repositories
