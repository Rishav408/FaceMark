import os
import csv
import cv2
import time
from datetime import datetime
import numpy as np
from collections import defaultdict

# -----------------------------
# Configuration
# -----------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
HAAR_PATH = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
MODEL_PATH = os.path.join(BASE_DIR, "trainer", "trainer.yml")
LABELS_PATH = os.path.join(BASE_DIR, "trainer", "labels.npy")
ATTENDANCE_DIR = os.path.join(BASE_DIR, "attendance_logs") # CSVs will be stored here
FRAME_RESIZE = (200, 200)            # must match training size
CONF_THRESHOLD = 80.0                # LBPH: lower conf = better; accept if conf < this
OUT_TIMEOUT_SEC = 120                # mark OUT if not seen for this many seconds
FPS_SMOOTHING = 0.9                  # for FPS readout; purely cosmetic

# -----------------------------
# Helpers: CSV & Dates
# -----------------------------
def ensure_dirs():
    os.makedirs(ATTENDANCE_DIR, exist_ok=True)

def today_str():
    return datetime.now().strftime("%Y-%m-%d")

def time_str(dt=None):
    if dt is None:
        dt = datetime.now()
    return dt.strftime("%H:%M:%S")

def csv_path_for_today():
    return os.path.join(ATTENDANCE_DIR, f"attendance_{today_str()}.csv")

def ensure_today_csv_exists():
    path = csv_path_for_today()
    if not os.path.exists(path):
        with open(path, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Name", "Date", "In_Time", "Out_Time"])
    return path

def load_existing_attendance():
    """
    Load existing entries for today so restarts don't lose state.
    Returns dict: name -> {"in": "HH:MM:SS", "out": "HH:MM:SS" or ""}
    """
    path = ensure_today_csv_exists()
    book = {}
    with open(path, mode="r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row.get("Date") == today_str():
                book[row["Name"]] = {"in": row.get("In_Time", ""), "out": row.get("Out_Time", "")}
    return book

def upsert_attendance_row(name, in_time, out_time):
    """
    Upsert (insert or update) a single row for a person for today.
    We keep exactly one row per Name for the day: first IN, last OUT.
    """
    path = ensure_today_csv_exists()
    rows = []
    found = False
    # Read all rows
    with open(path, mode="r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)

    # Update if today's row for this name exists
    for row in rows:
        if row["Name"] == name and row["Date"] == today_str():
            if not row["In_Time"]:
                row["In_Time"] = in_time
            # Only extend OUT forward in time
            if out_time:
                row["Out_Time"] = out_time
            found = True
            break

    # Insert new row if not found
    if not found:
        rows.append({"Name": name, "Date": today_str(), "In_Time": in_time, "Out_Time": out_time or ""})

    # Write back
    with open(path, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["Name", "Date", "In_Time", "Out_Time"])
        writer.writeheader()
        writer.writerows(rows)

# -----------------------------
# Load models
# -----------------------------
def load_models():
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(f"Trained model not found at {MODEL_PATH}. Run train.py first.")
    if not os.path.exists(LABELS_PATH):
        raise FileNotFoundError(f"Labels not found at {LABELS_PATH}. Run train.py first.")
    if not os.path.exists(HAAR_PATH):
        raise FileNotFoundError(f"Haar cascade missing at {HAAR_PATH}.")

    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.read(MODEL_PATH)
    label_dict = np.load(LABELS_PATH, allow_pickle=True).item()
    face_cascade = cv2.CascadeClassifier(HAAR_PATH)
    return recognizer, label_dict, face_cascade

# -----------------------------
# Main attendance loop
# -----------------------------
def main():
    ensure_dirs()
    recognizer, label_dict, face_cascade = load_models()

    # Attendance state in memory
    book = load_existing_attendance()  # name -> {"in": "...", "out": "..."}
    last_seen = defaultdict(lambda: 0.0)  # name -> unix timestamp of last detection
    has_in = set(name for name, v in book.items() if v.get("in"))  # already clocked in today

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        raise RuntimeError("Could not open webcam.")

    prev_t = time.time()
    fps = 0.0

    print("Attendance system running. Press 'q' to quit.")
    while True:
        ok, frame = cap.read()
        if not ok:
            print("Frame grab failed; exiting.")
            break

        # FPS
        now = time.time()
        dt = max(1e-6, now - prev_t)
        prev_t = now
        fps = FPS_SMOOTHING * fps + (1 - FPS_SMOOTHING) * (1.0 / dt)

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.2, minNeighbors=5, minSize=(60, 60))

        seen_names_this_frame = set()

        for (x, y, w, h) in faces:
            roi = gray[y:y+h, x:x+w]
            # IMPORTANT: resize to training size for LBPH
            roi = cv2.resize(roi, FRAME_RESIZE)

            id_, conf = recognizer.predict(roi)

            if conf < CONF_THRESHOLD and id_ in label_dict:
                name = label_dict[id_]
                seen_names_this_frame.add(name)

                # Draw green box and label
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 200, 0), 2)
                cv2.putText(frame, f"{name}  (conf:{conf:.1f})", (x, y - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 200, 0), 2)

                # Attendance logic
                last_seen[name] = now

                # IN: first time today
                if name not in has_in:
                    in_t = time_str()
                    has_in.add(name)
                    book[name] = {"in": in_t, "out": ""}
                    upsert_attendance_row(name, in_t, "")
                    print(f"[IN ] {name} at {in_t}")

                else:
                    # While visible, keep OUT as "now" (so last OUT is always latest seen)
                    # You can comment this block if you prefer OUT only after timeout.
                    out_t = time_str()
                    book.setdefault(name, {"in": "", "out": ""})
                    book[name]["out"] = out_t
                    upsert_attendance_row(name, book[name]["in"] or "", out_t)

            else:
                # Unknown face
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 0, 225), 2)
                cv2.putText(frame, "Unknown", (x, y - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 225), 2)

        # Timeout-based OUT marking (useful if you COMMENT the continuous-OUT block above)
        for name in list(has_in):
            if name not in seen_names_this_frame and last_seen[name] > 0:
                if now - last_seen[name] >= OUT_TIMEOUT_SEC:
                    # Only finalize if we don't already have a recent out time
                    # Here, we write last_seen timestamp as OUT to be precise
                    out_dt = datetime.fromtimestamp(last_seen[name])
                    out_t = time_str(out_dt)
                    book.setdefault(name, {"in": "", "out": ""})
                    if not book[name]["out"] or book[name]["out"] < out_t:
                        book[name]["out"] = out_t
                        upsert_attendance_row(name, book[name]["in"] or "", out_t)
                        print(f"[OUT] {name} at {out_t}")
                    # Prevent repeated logging
                    last_seen[name] = 0

        # HUD
        cv2.putText(frame, f"FPS: {fps:4.1f}", (10, 25),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(frame, f"Today: {today_str()}", (10, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        cv2.imshow("Face Recognition + Attendance", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()

    # Final safety write: make sure anyone currently visible is stamped with last seen time
    now = time.time()
    for name in has_in:
        if last_seen[name] > 0:
            out_dt = datetime.fromtimestamp(last_seen[name])
            out_t = time_str(out_dt)
            book.setdefault(name, {"in": "", "out": ""})
            if not book[name]["out"] or book[name]["out"] < out_t:
                book[name]["out"] = out_t
                upsert_attendance_row(name, book[name]["in"] or "", out_t)
                print(f"[FINAL OUT] {name} at {out_t}")

    print("Attendance saved to:", csv_path_for_today())

if __name__ == "__main__":
    main()
