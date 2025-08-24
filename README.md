# FaceMark - Face Recognition Attendance System

## Overview
FaceMark is a modern web-based face recognition attendance system that combines OpenCV's powerful computer vision capabilities with a user-friendly web interface. The system automates attendance tracking using facial recognition technology, eliminating the need for manual check-ins.

## Features
- 👥 Real-time face detection and recognition
- 📊 Automated attendance tracking
- 🌐 Web-based interface
- 📱 Responsive design
- 📈 Real-time statistics
- 📁 CSV-based attendance logs
- 🔄 Auto-refresh system status

## Tech Stack
- **Frontend**: HTML5, CSS3, JavaScript
- **Backend**: Python, Flask
- **Computer Vision**: OpenCV
- **Face Recognition**: LBPH (Local Binary Pattern Histogram)
- **Face Detection**: Haar Cascade Classifier

## Project Architecture

### Core System (`/core-system`)
- **create_dataset.py**: Captures and stores face images
- **train.py**: Trains the LBPH recognizer
- **recognize.py**: Handles real-time face recognition

### Backend (`/backend`)
- **app.py**: Flask server handling API requests
- API endpoints for:
  - Person management
  - Model training
  - Recognition control
  - Attendance tracking

### Frontend (`/frontend`)
- **index.html**: Main web interface
- **style.css**: Responsive styling
- **app.js**: Dynamic interface updates

## Directory Structure
```
FaceMark/
├── backend/
│   └── app.py
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── app.js
├── core-system/
│   ├── dataset/
│   ├── trainer/
│   │   ├── trainer.yml
│   │   └── labels.npy
│   ├── attendance_logs/
│   ├── create_dataset.py
│   ├── train.py
│   └── recognize.py
└── README.md
```

## Installation

1. Clone the repository
```bash
git clone https://github.com/yourusername/FaceMark.git
cd FaceMark
```

2. Create a virtual environment
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
```

3. Install dependencies
```bash
pip install -r requirements.txt
```

## Usage

1. Start the Flask server
```bash
cd backend
python app.py
```

2. Access the web interface
- Open `http://localhost:5000` in your browser
- The interface provides options to:
  - Add new persons
  - Start recognition
  - View attendance records
  - Monitor system status

## Working Pipeline

1. **Adding a New Person**
   - Click "Add New Person"
   - Enter person's name
   - System captures face images
   - Images stored in `dataset/{person_name}/`

2. **Training the Model**
   - System automatically trains after adding persons
   - Processes all datasets
   - Generates `trainer.yml` and `labels.npy`

3. **Recognition & Attendance**
   - Click "Start Recognition"
   - System detects faces in real-time
   - Matches faces with trained data
   - Automatically logs attendance

## API Endpoints

- `GET /api/status`: System status and statistics
- `GET /api/persons`: List of registered persons
- `POST /api/add-person`: Add new person
- `GET /api/train-model`: Train recognition model
- `GET /api/start-recognition`: Start recognition
- `GET /api/stop-recognition`: Stop recognition
- `GET /api/attendance`: Get attendance records

## Technical Details

### Face Detection
- Uses Haar Cascade Classifier
- XML-based cascade of classifiers
- Efficient for real-time detection

### Face Recognition
- LBPH (Local Binary Pattern Histogram)
- Advantages:
  - Light-independent
  - Rotation-tolerant
  - Simple and efficient

### Attendance System
- CSV-based logging
- Records:
  - Person name
  - Date
  - Check-in time
  - Check-out time

## Limitations
- Lighting sensitivity
- Face angle constraints
- Single camera support
- Basic recognition algorithm

## Future Improvements
- [ ] Deep learning-based face detection
- [ ] Advanced recognition algorithms
- [ ] Multi-camera support
- [ ] Database integration
- [ ] Mobile app support
- [ ] Enhanced security features

## Contributing
Contributions are welcome! Please feel free to submit a Pull Request.

## License
This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments
- OpenCV team for computer vision tools
- Flask team for the web framework
- Contributors and testers

## Author
Your Name
- GitHub: [@Rishav Singh](https://github.com/Rishav408)
- Email: rishav4805@gmail.com