from ultralytics import YOLO
import cv2
import serial
import time

# Load YOLOv11 nano model
model = YOLO('yolo11n.pt')

# Define your target class IDs
TARGET_CLASSES = {
    39: "Bottle",
    41: "Cup",
    40: "Wine Glass",
    63: "Laptop",
    67: "Cell Phone",
    73: "Book",
    58: "Potted Plant",
    75: "Vase",
    77: "Teddy Bear"
}

# Setup Arduino Serial Connection
# Replace with your Arduino port
# Mac: '/dev/cu.usbmodem14201'
# Linux: '/dev/ttyACM0'
# Windows: 'COM3'
try:
    arduino = serial.Serial('/dev/cu.usbserial-140', 9600, timeout=1)
    time.sleep(2)  # Wait for Arduino to initialize
    print("Arduino connected!")
    print(arduino.readline().decode().strip())
except Exception as e:
    print(f"Error connecting to Arduino: {e}")
    print("Please check the port name and try again")
    exit()

# Open webcam
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Error: Could not open webcam")
    exit()

print("Press 'q' to quit")
print(f"Detecting: {', '.join(TARGET_CLASSES.values())}")

# Track servo state
servo_active = False

while True:
    ret, frame = cap.read()
    
    if not ret:
        print("Error: Failed to capture frame")
        break
    
    # Run YOLOv11 detection
    results = model(frame, conf=0.5)
    
    # Create annotated frame
    annotated_frame = frame.copy()
    
    # Flag to check if any target object is detected
    object_detected = False
    
    # Process detections
    for result in results:
        boxes = result.boxes
        for box in boxes:
            class_id = int(box.cls[0])
            
            # Check if detected class is in our target list
            if class_id in TARGET_CLASSES:
                object_detected = True
                confidence = float(box.conf[0])
                class_name = TARGET_CLASSES[class_id]
                
                # Get bounding box coordinates
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                
                # Draw bounding box (green)
                cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                
                # Draw label
                label = f"{class_name}: {confidence:.2f}"
                cv2.putText(annotated_frame, label, (x1, y1 - 10),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
                
                print(f"✓ Detected: {class_name} (Confidence: {confidence:.2f})")
    
    # Control Servo based on detection
    if object_detected and not servo_active:
        # Move servo to detection position
        arduino.write(b'1')
        servo_active = True
        print("🔄 SERVO ACTIVATED - Object detected!")
    elif not object_detected and servo_active:
        # Return servo to initial position
        arduino.write(b'0')
        servo_active = False
        print("⏸️  SERVO RESET - No objects")
    
    # Display status on frame
    status_text = "SERVO: ACTIVE" if servo_active else "SERVO: IDLE"
    cv2.putText(annotated_frame, status_text, (10, 30),
               cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0) if servo_active else (0, 0, 255), 2)
    
    # Display the frame
    cv2.imshow('YOLOv11 + Arduino Servo Control', annotated_frame)
    
    # Press 'q' to quit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Cleanup
arduino.write(b'0')  # Return servo to initial position before exiting
cap.release()
cv2.destroyAllWindows()
arduino.close()
print("Program ended. Arduino disconnected.")