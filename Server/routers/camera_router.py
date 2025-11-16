from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from table_models import Cameras ,User
from schemas.schemas import CameraCreate, CameraResponse
from schemas.schemas import UserInDB
from utils.security import get_current_user
import cv2
from typing import List

router = APIRouter(
    prefix="/camera",
    tags=["Camera Management"]
)

def is_camera_accessible(cam_url: str) -> bool:
    cap = cv2.VideoCapture(cam_url)
    if cap.isOpened():
        cap.release()
        return True
    return False




@router.post("/add", response_model=CameraResponse)
def add_camera(camera: CameraCreate, db: Session = Depends(get_db)):
    existing_cam = db.query(Cameras).filter(
        Cameras.cam_url==camera.cam_url, Cameras.user_id==camera.user_id).first()
    if existing_cam:
        raise HTTPException(status_code=400, detail="camera already added") 
    if not is_camera_accessible(camera.cam_url):
        raise HTTPException(status_code=400, detail="Camera is not accessible. plaese check the URL or network connection" )
    new_camera = Cameras(cam_name=camera.cam_name, cam_url=camera.cam_url, user_id=camera.user_id)
    db.add(new_camera)
    db.commit()
    db.refresh(new_camera)
    return CameraResponse.from_orm(new_camera)


@router.get("/test")
def test_camera(camera: CameraCreate):
    if is_camera_accessible(camera.cam_url):
        return {"message":"Camera is accessible"}
    else:
        raise HTTPException(status_code=400, detail="camera not accessible")

@router.get("/list", response_model=List[CameraResponse])
def list_cameras(user_data: dict , db: Session = Depends(get_db)):#
    user_id = user_data.get("user_id")
    if not user_id:
        raise HTTPException(status_code=400, detail="user_id missing")
    cameras = db.query(Cameras).filter(Cameras.user_id == user_id).all()
    return cameras



@router.delete("/delete_camera/{cam_url}")
def delete_camera(cam_url: str,db:Session =Depends(get_db)):
    db.delete(db.query(Cameras).filter(Cameras.cam_url==cam_url).first())
    db.commit()
    raise  HTTPException(status_code=200, detail="Camera found")