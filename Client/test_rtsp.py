import cv2

url = "rtsp://Sourena:sorena1385@192.168.1.101:554/stream1"
cap = cv2.VideoCapture(url)

if not cap.isOpened():
    print("❌ Cannot open RTSP stream")
    exit()

print("✅ RTSP stream opened successfully!")

while True:
    ret, frame = cap.read()
    if not ret:
        print("⚠️ Frame not received, stream might have ended")
        break

    cv2.imshow("Live Stream", frame)

 
    if cv2.waitKey(1) & 0xFF == ord('q'):
        print("🛑 Stream closed by user.")
        break

cap.release()
cv2.destroyAllWindows()

