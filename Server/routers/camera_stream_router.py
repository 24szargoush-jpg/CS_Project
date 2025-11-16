from fastapi import APIRouter , Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from database import get_db 
from table_models import Cameras
from utils.security import get_current_user
import cv2

router = APIRouter(
    prefix="/camera_stream",
    tags=["Camera Stream"]
)

def generate_frames(cam_url):
    cap= cv2.VideoCapture(cam_url)
    if not cap.isOpened():
        raise HTTPException(status_code=404,detail="Cannot open camera stream")
    
    print("send from server successfully")
    while True:
        success, frame = cap.read()
        if not success:
            break

        _, buffer = cv2.imencode('.jpg',frame)
        frame_bytes = buffer.tobytes()
        yield(b'--frame\r\n'b'Content-type/jpeg\r\n\r\n'+ frame_bytes + b'\r\n')
    cap.release()

@router.get("/{cam_url}")
def stream_camera(cam_url: str, current_user=Depends(get_current_user),db: Session = Depends(get_db)):
    cam = db.query(Cameras).filter(Cameras.cam_url == cam_url, Cameras.id== current_user.id).first()
    if not cam:
        raise HTTPException(status_code=404, detail="Camera not found")
    
    print("send from server successfully")
    return StreamingResponse(generate_frames(cam_url),media_type='multipart/x-mixed; boundary=frame')