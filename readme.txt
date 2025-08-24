=======================================================
   FACE DETECTION & RECOGNITION (OpenCV + LBPH)
=======================================================

PROJECT GOAL
------------
This project implements a real-time face detection and recognition 
system using OpenCV without the "face_recognition" library. 
It uses Haar Cascade classifiers for face detection and 
the LBPH (Local Binary Pattern Histogram) algorithm for recognition.

The system can:
1. Capture and store face images for new users.
2. Train a recognizer on the stored dataset.
3. Recognize faces in real-time from webcam feed.

-------------------------------------------------------

PROJECT ARCHITECTURE
--------------------
The project consists of 3 major modules:

1. Data Collection (create_dataset.py)
   - Uses webcam to detect faces with Haar Cascade.
   - Captures multiple face images of a person.
   - Stores them in a dedicated folder inside "dataset/".

2. Training (train.py)
   - Reads all collected datasets of each person.
   - Resizes face images to a fixed size (200x200).
   - Trains the LBPH recognizer on these images.
   - Saves trained model (trainer.yml) and label dictionary (labels.npy).

3. Recognition (recognize.py)
   - Loads trained LBPH model and label dictionary.
   - Captures real-time video from webcam.
   - Detects faces using Haar Cascade.
   - Predicts identity using trained recognizer.
   - Displays person name with confidence percentage.

-------------------------------------------------------

WORKING PIPELINE
----------------
Step 1: Capture Dataset
   - Run `create_dataset.py`
   - Enter person's name (e.g., "rishav")
   - Script captures ~100 face images and saves them in dataset/person_name/

Step 2: Train Model
   - Run `train.py`
   - Script processes all datasets, resizes faces, and trains LBPH model.
   - Model saved as trainer/trainer.yml
   - Labels saved as trainer/labels.npy

Step 3: Real-Time Recognition
   - Run `recognize.py`
   - Script loads trained model and starts webcam.
   - Draws bounding boxes around faces.
   - Displays predicted name with confidence.
   - If not recognized, shows "Unknown".

-------------------------------------------------------

ALGORITHMS USED
----------------
1. Haar Cascade Classifier
   - Classical machine learning approach for face detection.
   - Works by scanning the image for patterns using Haar features.

2. LBPH Face Recognizer
   - Local Binary Patterns Histogram algorithm.
   - Converts face image into binary patterns and histograms.
   - Compares histograms to recognize identity.
   - Robust against lighting changes and works with grayscale images.

-------------------------------------------------------

FOLDER STRUCTURE
----------------
face_recognition_project/
│── dataset/                # Training images (per person)
│   ├── rishav/
│   ├── aditya/
│── trainer/                # Trained model and labels
│   ├── trainer.yml
│   ├── labels.npy
│── haarcascade/            # Haar Cascade XML file
│   └── haarcascade_frontalface_default.xml
│── create_dataset.py       # Capture face dataset
│── train.py                # Train recognizer
│── recognize.py            # Real-time recognition
│── requirements.txt        # Dependencies
│── README.txt              # Project explanation

-------------------------------------------------------

HOW TO RUN
----------
1. Install dependencies:
   pip install -r requirements.txt

2. Capture dataset for each person:
   python create_dataset.py

3. Train the model:
   python train.py

4. Start recognition:
   python recognize.py

-------------------------------------------------------

LIMITATIONS
-----------
- Accuracy depends on quality and quantity of dataset images.
- Haar Cascade may fail in poor lighting or unusual angles.
- LBPH is good for small datasets but not state-of-the-art.

-------------------------------------------------------

FUTURE IMPROVEMENTS
-------------------
- Replace Haar Cascade with DNN-based face detector (ResNet SSD).
- Replace LBPH with deep learning embeddings (FaceNet / ArcFace).
- Add database for storing embeddings.
- Support for multiple cameras and video files.
- GUI or web interface for easier interaction.

=======================================================
   PROJECT COMPLETE - REAL-TIME FACE RECOGNITION SYSTEM
=======================================================
