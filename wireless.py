import cv2
import numpy as np
import mediapipe as mp
import socket
import time

# --- WIRELESS CONFIGURATION ---
ESP32_IP = "10.170.75.212"  # <--- Replace with the IP shown in Arduino Serial Monitor
ESP32_PORT = 1234
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

# Initialize MediaPipe
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

def get_finger_states(lm, hand_label):
    fingers = []
    # Thumb Logic
    thumb_tip_x = lm[4][0]
    thumb_ip_x = lm[3][0]
    
    if hand_label == "Right":
        fingers.append(1 if thumb_tip_x < thumb_ip_x else 0)
    else:
        fingers.append(1 if thumb_tip_x > thumb_ip_x else 0)

    # Fingers Logic (Index to Pinky)
    finger_tips = [8, 12, 16, 20]
    finger_pips = [6, 10, 14, 18]
    for tip, pip in zip(finger_tips, finger_pips):
        fingers.append(1 if lm[tip][1] < lm[pip][1] else 0)
    return fingers

def classify_gesture(fingers):
    if fingers == [0, 1, 0, 0, 0]: return "ONE"
    if fingers == [0, 1, 1, 0, 0]: return "TWO"
    if fingers == [0, 1, 1, 1, 0]: return "THREE"
    if fingers == [0, 1, 1, 1, 1]: return "FOUR"
    if fingers == [1, 1, 1, 1, 1]: return "FIVE"
    if fingers == [1, 0, 0, 0, 0]: return "THUMBS UP" 
    if fingers == [0, 0, 0, 0, 0]: return "ZERO/FIST"
    return None

def main():
    cap = cv2.VideoCapture("http://10.170.75.234:81/stream")
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    
    hands = mp_hands.Hands(
        max_num_hands=1,
        min_detection_confidence=0.8,
        min_tracking_confidence=0.8
    )

    oldgesture = "None"
    old_mp_label = "None"

    print(f"Sending data to {ESP32_IP}:{ESP32_PORT}")

    while True:
        ret, frame = cap.read()
        if not ret: break

        frame = cv2.flip(frame, 1)
        h, w, _ = frame.shape
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb)

        if results.multi_hand_landmarks:
            hand_lm = results.multi_hand_landmarks[0]
            mp_label = results.multi_handedness[0].classification[0].label
            
            lm = [[int(p.x * w), int(p.y * h)] for p in hand_lm.landmark]
            fingers = get_finger_states(lm, mp_label)
            current_gesture = classify_gesture(fingers)

            mp_draw.draw_landmarks(frame, hand_lm, mp_hands.HAND_CONNECTIONS)
            cv2.putText(frame, f"Gesture: {current_gesture}", (20, 100), 
                        cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 255), 3)

            if current_gesture != oldgesture or mp_label != old_mp_label:
                command = None
                
                if current_gesture == "ONE":
                    command = b'1' if mp_label == "Right" else b'5'
                elif current_gesture == "TWO":
                    command = b'2' if mp_label == "Right" else b'6'
                elif current_gesture == "THREE":
                    command = b'3' if mp_label == "Right" else b'7'
                elif current_gesture == "FOUR":
                    command = b'4' if mp_label == "Right" else b'8'
                elif current_gesture in ["ZERO/FIST", "ZERO"]:
                    command = b'0'

                if command:
                    sock.sendto(command, (ESP32_IP, ESP32_PORT))
                    print(f"Sent {command} to ESP32")

                oldgesture = current_gesture
                old_mp_label = mp_label

        cv2.imshow("Wireless Gesture Control", frame)
        if cv2.waitKey(1) == ord('q'): break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()