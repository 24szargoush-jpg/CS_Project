import cv2

url = "rtsp://Sourena:sorena1385@192.168.1.111:554/stream1"

cap = cv2.VideoCapture(url)

if not cap.isOpened():
    print("❌ Cannot open RTSP stream")
else:
    print("✅ Stream opened successfully")
    while True:
        ret, frame = cap.read()
        if not ret:
            print("⚠️ Frame not received, stream may be closed")
            break
        cv2.imshow("RTSP Stream", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

cap.release()
cv2.destroyAllWindows()

