from flask import Flask, jsonify, request, send_file
import os
import csv
import sys
import subprocess
import threading
from datetime import datetime

app = Flask(
    __name__,
    static_folder=os.path.join(os.path.dirname(__file__), '..', 'frontend'),
    static_url_path='/frontend'
)

# CORS headers to allow frontend-backend communication
@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
    return response

# Global variables to track system status
recognition_active = False
recognition_process = None

@app.route('/')
def home():
    # Serve frontend index.html
    index_path = os.path.join(os.path.dirname(__file__), '..', 'frontend', 'index.html')
    return send_file(index_path)

@app.route('/api/status')
def status():
    """Get system status"""
    # Count registered persons
    person_count = 0
    dataset_path = os.path.join(os.path.dirname(__file__), '..', 'core-system', 'dataset')
    if os.path.exists(dataset_path):
        person_count = len([name for name in os.listdir(dataset_path) 
                          if os.path.isdir(os.path.join(dataset_path, name))])
    
    # Count today's attendance records
    attendance_count = 0
    today = datetime.now().strftime("%Y-%m-%d")
    csv_path = os.path.join(
        os.path.dirname(__file__),
        '..',
        'core-system',
        'attendance_logs',
        f'attendance_{today}.csv'
    )
    if os.path.exists(csv_path):
        with open(csv_path, 'r') as f:
            reader = csv.reader(f)
            attendance_count = sum(1 for row in reader) - 1  # Subtract header
    
    return jsonify({
        "recognition_active": recognition_active,
        "registered_persons": person_count,
        "today_attendance": attendance_count
    })

@app.route('/api/persons')
def list_persons():
    """Get list of all registered persons"""
    persons = []
    if os.path.exists('../core-system/dataset'):
        persons = [name for name in os.listdir('../core-system/dataset') if os.path.isdir(os.path.join('../core-system/dataset', name))]
    
    return jsonify({"persons": persons})

@app.route('/api/add-person', methods=['POST'])
def add_person():
    """Add a new person to the dataset"""
    data = request.json
    name = data.get('name')
    
    if not name:
        return jsonify({"error": "Name is required"}), 400
    
    try:
        process = subprocess.Popen(
            [sys.executable, os.path.join(os.path.dirname(__file__), '..', 'core-system', 'create_dataset.py')],
            stdin=subprocess.PIPE,
            text=True,
            cwd=os.path.join(os.path.dirname(__file__), '..', 'core-system')
        )
        process.communicate(input=name + '\n')
        
        if process.returncode == 0:
            return jsonify({"message": f"Person {name} added successfully"})
        else:
            return jsonify({"error": "Failed to add person"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/train-model')
def train_model():
    """Train the face recognition model"""
    try:
        result = subprocess.run(
            [sys.executable, os.path.join(os.path.dirname(__file__), '..', 'core-system', 'train.py')],
            capture_output=True,
            text=True,
            cwd=os.path.join(os.path.dirname(__file__), '..', 'core-system')
        )
        
        if result.returncode == 0:
            return jsonify({"message": "Model trained successfully"})
        else:
            return jsonify({"error": result.stderr}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/start-recognition')
def start_recognition():
    """Start the face recognition process"""
    global recognition_active, recognition_process
    
    if recognition_active:
        return jsonify({"error": "Recognition is already active"}), 400
    
    try:
        # Start recognition in a separate process
        recognition_process = subprocess.Popen(
            [sys.executable, os.path.join(os.path.dirname(__file__), '..', 'core-system', 'recognize.py')],
            cwd=os.path.join(os.path.dirname(__file__), '..', 'core-system')
        )
        recognition_active = True
        
        # Monitor the process in a separate thread
        def monitor_process():
            global recognition_active
            recognition_process.wait()
            recognition_active = False
        
        thread = threading.Thread(target=monitor_process)
        thread.daemon = True
        thread.start()
        
        return jsonify({"message": "Recognition started"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/stop-recognition')
def stop_recognition():
    """Stop the face recognition process"""
    global recognition_active, recognition_process
    
    if not recognition_active:
        return jsonify({"error": "Recognition is not active"}), 400
    
    try:
        # Terminate the recognition process
        recognition_process.terminate()
        recognition_active = False
        
        return jsonify({"message": "Recognition stopped"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/attendance')
def get_attendance():
    """Get attendance data for a specific date or today"""
    try:
        date = request.args.get('date', datetime.now().strftime("%Y-%m-%d"))
        csv_path = os.path.join(
            os.path.dirname(__file__), 
            '..', 
            'core-system',
            'attendance_logs',
            f'attendance_{date}.csv'
        )
        
        if not os.path.exists(csv_path):
            return jsonify({
                "date": date,
                "attendance": [],
                "message": "No attendance records for this date"
            })
        
        attendance_data = []
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                attendance_data.append({
                    "Name": row.get("Name", ""),
                    "Date": row.get("Date", ""),
                    "In_Time": row.get("In_Time", ""),
                    "Out_Time": row.get("Out_Time", "")
                })
        
        return jsonify({
            "date": date,
            "attendance": attendance_data,
            "message": "Success"
        })
    except Exception as e:
        return jsonify({
            "error": str(e),
            "date": date,
            "attendance": []
        }), 500

if __name__ == '__main__':
    # Create necessary directories if they don't exist
    os.makedirs('../core-system/dataset', exist_ok=True)
    os.makedirs('../core-system/attendance_logs', exist_ok=True)
    os.makedirs('../core-system/trainer', exist_ok=True)
    os.makedirs('../core-system/haarcascade', exist_ok=True)
    
    # Check if Haar Cascade file exists
    if not os.path.exists('../core-system/haarcascade/haarcascade_frontalface_default.xml'):
        print("Warning: Haar Cascade file not found. Please download it from OpenCV repository.")
    
    app.run(debug=True, port=5000)