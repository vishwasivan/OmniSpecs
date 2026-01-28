import cv2
import numpy as np
import mediapipe as mp
import pyttsx3
import threading

# --------------------------
# Voice Engine Setup
# --------------------------
engine = pyttsx3.init()
engine.setProperty('rate', 150) # Speaking speed

def speak(text):
    """Function to speak text in a separate thread to prevent UI lag."""
    def run_speech():
        engine.say(text)
        engine.runAndWait()
    threading.Thread(target=run_speech, daemon=True).start()

# --------------------------
# Object Detection Setup
# --------------------------
import os

# Get the directory where your script is located
base_path = r"D:\hand_gesture_detection-master"

config_file = os.path.join(base_path, 'ssd_mobilenet_v3_large_coco_2020_01_14.pbtxt')
frozen_model = os.path.join(base_path, 'frozen_inference_graph.pb')

# Check if they actually exist before loading
if not os.path.exists(config_file) or not os.path.exists(frozen_model):
    print(f"ERROR: Model files not found in {base_path}")
    print("Please ensure you downloaded the .pb and .pbtxt files.")
    exit()

net = cv2.dnn_DetectionModel(frozen_model, config_file)
# Load Labels
classLabels = []
# Change this line:
with open(os.path.join(base_path, 'coco.names'), 'rt') as f:
    classLabels = f.read().rstrip('\n').split('\n')

net.setInputSize(320, 320)
net.setInputScale(1.0/127.5)
net.setInputMean((127.5, 127.5, 127.5))
net.setInputSwapRB(True)

# --------------------------
# MediaPipe & Hand Logic
# --------------------------
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

def get_finger_states(lm, hand_label):
    fingers = []
    # Thumb logic
    thumb_tip_x = lm[4][0]
    thumb_ip_x = lm[3][0]
    if hand_label == "Right":
        fingers.append(1 if thumb_tip_x < thumb_ip_x else 0)
    else:
        fingers.append(1 if thumb_tip_x > thumb_ip_x else 0)
    
    # Fingers logic (Vertical)
    for tip, pip in zip([8, 12, 16, 20], [6, 10, 14, 18]):
        fingers.append(1 if lm[tip][1] < lm[pip][1] else 0)
    return fingers

def classify_gesture(fingers):
    if fingers == [0, 1, 0, 0, 0]: return "ONE"
    if fingers == [0, 1, 1, 0, 0]: return "TWO"
    if fingers == [1, 1, 1, 1, 1]: return "FIVE"
    if fingers == [0, 0, 0, 0, 0]: return "FIST"
    return None

# --------------------------
# Main Program
# --------------------------
def main():
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

    hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)
    
    last_spoken_object = ""
    old_gesture = ""

    while True:
        ret, frame = cap.read()
        if not ret: break

        frame = cv2.flip(frame, 1)
        h, w, _ = frame.shape
        
        # 1. OBJECT DETECTION
        class_ids, confs, bbox = net.detect(frame, confThreshold=0.5)
        
        detected_objects = []
        if len(class_ids) != 0:
            for class_id, conf, boxes in zip(class_ids.flatten(), confs.flatten(), bbox):
                label = classLabels[class_id-1]
                detected_objects.append(label)
                
                # Draw visual cues
                cv2.rectangle(frame, boxes, (0, 255, 0), 2)
                cv2.putText(frame, label, (boxes[0], boxes[1]-10), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

        # 2. GESTURE RECOGNITION
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb)

        if results.multi_hand_landmarks:
            hand_lm = results.multi_hand_landmarks[0]
            label = results.multi_handedness[0].classification[0].label
            lm = [[int(p.x * w), int(p.y * h)] for p in hand_lm.landmark]
            
            fingers = get_finger_states(lm, label)
            current_gesture = classify_gesture(fingers)

            # Draw Hand Landmarks
            mp_draw.draw_landmarks(frame, hand_lm, mp_hands.HAND_CONNECTIONS)

            # ASSISTIVE LOGIC:
            # If the user holds up 'ONE' finger, speak the name of the main object detected
            if current_gesture == "ONE" and detected_objects:
                main_obj = detected_objects[0]
                if main_obj != last_spoken_object:
                    speak(f"I see a {main_obj}")
                    last_spoken_object = main_obj

            # Reset logic: If they make a FIST, clear the last spoken memory
            if current_gesture == "FIST":
                last_spoken_object = ""

        cv2.imshow("Assistive AI", frame)
        if cv2.waitKey(1) == ord('q'): break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()