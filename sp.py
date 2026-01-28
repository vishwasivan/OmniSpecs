import socket
import speech_recognition as sr
import numpy as np

# 1. Setup Server
server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.bind(('0.0.0.0', 5000))
server_socket.listen(1)

print("Waiting for ESP32...")
conn, addr = server_socket.accept()
print(f"Connected by {addr}")

recognizer = sr.Recognizer()
# Adjust these to make it more sensitive
recognizer.energy_threshold = 500 
recognizer.dynamic_energy_threshold = True

try:
    while True:
        # 2. Read a chunk of data (approx 3 seconds of audio at 16kHz)
        # 16000 samples/sec * 2 bytes/sample * 3 seconds = 96000 bytes
        raw_data = conn.recv(96000)
        
        if not raw_data:
            break

        # 3. Audio Level Check (Helps you debug if the mic is working)
        audio_array = np.frombuffer(raw_data, dtype=np.int16)
        amplitude = np.max(np.abs(audio_array))
        print(f"Signal Level: {amplitude}", end='\r')

        if amplitude > 500: # Only try to translate if there is actual sound
            try:
                # Convert raw bytes to AudioData
                audio = sr.AudioData(raw_data, 16000, 2)
                
                # 4. Use Google Speech Recognition
                text = recognizer.recognize_google(audio)
                print(f"\nCaptured Text: {text}")
            except sr.UnknownValueError:
                # This means it heard sound but couldn't make out words
                pass
            except sr.RequestError as e:
                print(f"\nCould not request results; {e}")
        
finally:
    conn.close()
    server_socket.close()