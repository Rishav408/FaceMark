import cv2
import os

# Load Haar Cascade
face_cascade = cv2.CascadeClassifier("haarcascade/haarcascade_frontalface_default.xml")

# Ask for person name
person_name = input("Enter person name: ").strip()
data_path = f"dataset/{person_name}"

# Create folder if not exists
os.makedirs(data_path, exist_ok=True)

cap = cv2.VideoCapture(0)
count = 0

print("Capturing face images. Press 'q' to quit.")

while True:
    ret, frame = cap.read()
    if not ret:
        break
    
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)

    for (x,y,w,h) in faces:
        count += 1
        face = gray[y:y+h, x:x+w]
        cv2.imwrite(f"{data_path}/{count}.jpg", face)
        cv2.rectangle(frame,(x,y),(x+w,y+h),(255,0,0),2)
        cv2.putText(frame, f"Image {count}", (x,y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,0,0), 2)

    cv2.imshow("Face Capture", frame)

    if cv2.waitKey(1) & 0xFF == ord('q') or count >= 100:
        break

cap.release()
cv2.destroyAllWindows()
print(f"Dataset created at {data_path}")
