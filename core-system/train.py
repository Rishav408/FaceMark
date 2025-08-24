import cv2
import os
import numpy as np

# -----------------------------
# Configuration
# -----------------------------
# Dataset folder: put subfolders as person names, with images inside
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
dataset_path = os.path.join(BASE_DIR, "dataset")
trainer_path = os.path.join(BASE_DIR, "trainer")
os.makedirs(trainer_path, exist_ok=True)

# Haar cascade (use OpenCV’s built-in path)
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

recognizer = cv2.face.LBPHFaceRecognizer_create()

faces, labels, label_dict = [], [], {}
label_id = 0
IMG_SIZE = (200, 200)  # Must match FRAME_RESIZE in recognize.py

# -----------------------------
# Read dataset
# -----------------------------
for person_name in os.listdir(dataset_path):
    person_folder = os.path.join(dataset_path, person_name)
    if not os.path.isdir(person_folder):
        continue

    label_dict[label_id] = person_name

    for image_name in os.listdir(person_folder):
        img_path = os.path.join(person_folder, image_name)
        img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
        if img is None:
            continue

        # Resize to fixed size
        img_resized = cv2.resize(img, IMG_SIZE)

        faces.append(img_resized)
        labels.append(label_id)

    label_id += 1

faces = np.array(faces)
labels = np.array(labels)

print(f"Training on {len(faces)} images of {len(label_dict)} persons...")

# -----------------------------
# Train model
# -----------------------------
recognizer.train(faces, labels)

# Save outputs inside trainer/
recognizer.save(os.path.join(trainer_path, "trainer.yml"))
np.save(os.path.join(trainer_path, "labels.npy"), label_dict)

# Change the final print statement to avoid encoding issues
print("Training complete. Model and labels saved in: " + str(trainer_path))
