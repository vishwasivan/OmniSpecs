import cv2
import numpy as np
import mediapipe as mp

# Initialize MediaPipe
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

# --------------------------
# Finger State Detection
# --------------------------
def get_finger_states(lm, hand_label):
    """
    Returns: [thumb, index, middle, ring, pinky] (1=open, 0=closed)
    
    Logic:
    - Fingers (Index to Pinky): Open if TIP is above PIP (y-axis).
    - Thumb: Open if TIP is 'outside' the IP joint (x-axis), dependent on hand label.
    """
    # Landmark Indices
    # Thumb: 4=Tip, 3=IP, 2=MCP
    # Index: 8=Tip, 6=PIP
    # Middle: 12=Tip, 10=PIP
    # Ring: 16=Tip, 14=PIP
    # Pinky: 20=Tip, 18=PIP
    
    fingers = []
    
    # 1. THUMB LOGIC (Adaptive to Left/Right)
    # Note: On a flipped image (mirror view), "Left" appears on the left side of screen.
    # We compare Thumb Tip (4) x-coord with IP (3) x-coord.
    
    thumb_tip_x = lm[4][0]
    thumb_ip_x = lm[3][0]
    
    if hand_label == "Right":
        # For Right hand, thumb is on the left side of the hand.
        # Open if Tip is to the LEFT of IP (smaller X value)
        if thumb_tip_x < thumb_ip_x:
            fingers.append(1)
        else:
            fingers.append(0)
    else: # Left Hand
        # For Left hand, thumb is on the right side of the hand.
        # Open if Tip is to the RIGHT of IP (larger X value)
        if thumb_tip_x > thumb_ip_x:
            fingers.append(1)
        else:
            fingers.append(0)

    # 2. FINGERS LOGIC (Vertical)
    # Check if Tip y < PIP y (Remember: Y=0 is top of screen)
    # Indices: Index(8,6), Middle(12,10), Ring(16,14), Pinky(20,18)
    finger_tips = [8, 12, 16, 20]
    finger_pips = [6, 10, 14, 18]
    
    for tip, pip in zip(finger_tips, finger_pips):
        if lm[tip][1] < lm[pip][1]:
            fingers.append(1)
        else:
            fingers.append(0)

    return fingers


# --------------------------
# Gesture Classification
# --------------------------
def classify_gesture(fingers):
    # Determine gesture based on binary array
    if fingers == [0, 1, 0, 0, 0]: return "ONE"
    if fingers == [0, 1, 1, 0, 0]: return "TWO"
    if fingers == [0, 1, 1, 1, 0]: return "THREE"
    if fingers == [0, 1, 1, 1, 1]: return "FOUR"
    if fingers == [1, 1, 1, 1, 1]: return "FIVE"
    if fingers == [1, 0, 0, 0, 0]: return "THUMBS UP" 
    if fingers == [0, 0, 0, 0, 0]: return "ZERO/FIST"
    
    return None # Undefined gesture


#ESP32 
import serial
import time

# --------------------------
# Setup Serial
# --------------------------
# REPLACE 'COM3' with your port (Windows: COMx, Mac/Linux: /dev/ttyUSBx)
# esp = serial.Serial('COM3', 9600, timeout=1) 
# time.sleep(2) # Wait for connection to stabilize

# def send_to_esp(gesture):
#     if gesture == "ONE":
#         esp.write(b'1') # Send byte '1'
#     elif gesture == "TWO":
#         esp.write(b'2')
#     elif gesture == "FIVE":
#         esp.write(b'5')





# --------------------------
# Main Program
# --------------------------
def main():
    # URL for ESP32-CAM
    cap = cv2.VideoCapture("http://10.170.75.234:81/stream")#"http://10.170.75.234:81/stream"
    
    # OPTIMIZATION: Set buffer size to 1 to reduce WiFi lag
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

    # Initialize Serial for the Controller ESP32
    esp = serial.Serial('COM8', 9600, timeout=1) 
    time.sleep(2)
    
    hands = mp_hands.Hands(
        max_num_hands=1,
        min_detection_confidence=0.8,
        min_tracking_confidence=0.8
    )

    oldgesture = "None" # Initialize with a string
    old_mp_label = "None"
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Failed to grab frame")
            break

        # 1. Flip and Process
        frame = cv2.flip(frame, 1)
        h, w, _ = frame.shape
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb)

        current_gesture = None # Reset gesture for this frame

        if results.multi_hand_landmarks:
            hand_lm = results.multi_hand_landmarks[0]
            mp_label = results.multi_handedness[0].classification[0].label

            lm = []
            for p in hand_lm.landmark:
                lm.append([int(p.x * w), int(p.y * h)])

            fingers = get_finger_states(lm, mp_label)
            current_gesture = classify_gesture(fingers)

            # Draw Landmarks
            mp_draw.draw_landmarks(frame, hand_lm, mp_hands.HAND_CONNECTIONS)
            
            # Display Text
            cv2.putText(frame, f"Gesture: {current_gesture}", (20, 100), 
                        cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 255), 3)

            # --- LOGIC FIX START ---
            # Only send data if the gesture is VALID and DIFFERENT from the last one
            if current_gesture != oldgesture or mp_label != old_mp_label:
                print("detection:",mp_label,current_gesture)
                if current_gesture == "FIVE":
                    # if mp_label=="Right":
                        
                    print("Turning ON relay 5")
                    # esp.write(b'5')
                elif current_gesture == "FOUR":
                    if mp_label=="Right":
                        print("Turning ON relay 4")
                        esp.write(b'4')
                    elif mp_label=="Left":
                        print("Turning Off relay 4")
                        esp.write(b'8')
                elif current_gesture == "THREE":
                    if mp_label=="Right":
                        print("Turning ON relay 3")
                        esp.write(b'3')
                    elif mp_label=="Left":
                        print("Turning Off relay 3")
                        esp.write(b'7')
                elif current_gesture == "TWO":
                    if mp_label=="Right":
                        print("Turning ON relay 2")
                        esp.write(b'2')
                    elif mp_label=="Left":
                        print("Turning Off relay 2")
                        esp.write(b'6')
                elif current_gesture == "ONE":
                    if mp_label=="Right":
                        print("Turning ON relay 1")
                        esp.write(b'1')
                    elif mp_label=="Left":
                        print("Turning Off relay 1")
                        esp.write(b'5')
                
                elif current_gesture == "ZERO" or current_gesture == "ZERO/FIST":
                    print("Turning LED ON")
                    esp.write(b'0')

                # Update state immediately
                oldgesture = current_gesture
                old_mp_label=mp_label
            # --- LOGIC FIX END ---

        cv2.imshow("High Accuracy Gesture", frame)
        if cv2.waitKey(1) == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()