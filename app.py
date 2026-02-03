from flask import Flask, render_template, request, jsonify, send_from_directory
import cv2
import numpy as np
import os
import base64
from datetime import datetime
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['RESULT_FOLDER'] = 'results'
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'gif', 'mp4', 'avi', 'mov'}

# Create necessary directories
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['RESULT_FOLDER'], exist_ok=True)

# Load the cascade classifier
gun_cascade = cv2.CascadeClassifier('cascadef2.xml')

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def is_video(filename):
    return filename.rsplit('.', 1)[1].lower() in {'mp4', 'avi', 'mov'}

def detect_gun_in_image(image_path):
    """Detect guns in an image and return annotated image with detection info"""
    img = cv2.imread(image_path)
    if img is None:
        return None, {"error": "Could not load image"}
    
    # Detect guns
    guns = gun_cascade.detectMultiScale(img, 1.15, 5)
    
    detected = len(guns) > 0
    detection_info = {
        "detected": detected,
        "count": len(guns),
        "detections": []
    }
    
    # Draw bounding boxes
    for i, (x, y, w, h) in enumerate(guns):
        cv2.rectangle(img, (x, y), (x+w, y+h), (0, 0, 255), 3)
        cv2.putText(img, f"WEAPON {i+1}", (x+10, y-10), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255), 2)
        detection_info["detections"].append({
            "id": i+1,
            "x": int(x),
            "y": int(y),
            "width": int(w),
            "height": int(h)
        })
    
    # Add timestamp
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cv2.putText(img, timestamp, (10, img.shape[0] - 10), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
    
    # Save result
    result_filename = f"result_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
    result_path = os.path.join(app.config['RESULT_FOLDER'], result_filename)
    cv2.imwrite(result_path, img)
    
    return result_filename, detection_info

def detect_gun_in_video(video_path):
    """Detect guns in video and return info about detections"""
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        return None, {"error": "Could not open video"}
    
    frame_count = 0
    detection_frames = []
    total_detections = 0
    
    # Get video properties
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    
    # Create video writer
    result_filename = f"result_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4"
    result_path = os.path.join(app.config['RESULT_FOLDER'], result_filename)
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(result_path, fourcc, fps, (width, height))
    
    # Try multiple detection parameters for better accuracy
    scale_factors = [1.05, 1.1, 1.15, 1.2]
    min_neighbors_list = [3, 4, 5]
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        frame_count += 1
        
        # Try multiple detection parameters
        all_detections = []
        for scale in scale_factors:
            for min_neighbors in min_neighbors_list:
                guns = gun_cascade.detectMultiScale(frame, scale, min_neighbors)
                if len(guns) > 0:
                    all_detections.extend(guns)
        
        # Remove duplicate detections (non-maximum suppression)
        if len(all_detections) > 0:
            # Convert to list and remove duplicates
            unique_detections = []
            for detection in all_detections:
                is_duplicate = False
                for unique in unique_detections:
                    # Check if detections overlap significantly
                    x1, y1, w1, h1 = detection
                    x2, y2, w2, h2 = unique
                    if abs(x1 - x2) < 50 and abs(y1 - y2) < 50:
                        is_duplicate = True
                        break
                if not is_duplicate:
                    unique_detections.append(detection)
            
            guns = unique_detections
        else:
            guns = []
        
        if len(guns) > 0:
            total_detections += len(guns)
            detection_frames.append(frame_count)
            
            # Draw bounding boxes
            for (x, y, w, h) in guns:
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 0, 255), 3)
                cv2.putText(frame, "WEAPON DETECTED", (x+10, y-10), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255), 2)
        
        # Add frame number
        cv2.putText(frame, f"Frame: {frame_count}", (10, 30), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        out.write(frame)
    
    cap.release()
    out.release()
    
    detection_info = {
        "detected": len(detection_frames) > 0,
        "total_frames": frame_count,
        "detection_frames": detection_frames,
        "total_detections": total_detections
    }
    
    return result_filename, detection_info

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400
    
    if not allowed_file(file.filename):
        return jsonify({"error": "Invalid file type"}), 400
    
    # Save uploaded file
    filename = secure_filename(file.filename)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"{timestamp}_{filename}"
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)
    
    # Process file
    try:
        if is_video(filename):
            result_filename, detection_info = detect_gun_in_video(filepath)
        else:
            result_filename, detection_info = detect_gun_in_image(filepath)
        
        if result_filename is None:
            return jsonify(detection_info), 500
        
        return jsonify({
            "success": True,
            "result_file": result_filename,
            "detection_info": detection_info
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/results/<filename>')
def get_result(filename):
    return send_from_directory(app.config['RESULT_FOLDER'], filename)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
