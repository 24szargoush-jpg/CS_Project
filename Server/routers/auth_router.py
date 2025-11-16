#This will hold login or signup routes

from fastapi import APIRouter, Depends, HTTPException, status 
from sqlalchemy.orm import Session
from database import get_db
from table_models import User, Cameras
from schemas.schemas import UserCreate, UserResponse , UserLogin
from utils.security import hash_password

from utils.security import verify_password, create_access_token

from fastapi.security import OAuth2PasswordRequestForm

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)
@router.post("/signup", response_model=UserResponse)
def signup(user_data: UserCreate, db: Session = Depends(get_db)):
    #check if email or username exist
    existing_user = db.query(User).filter(
        (User.username == user_data.username) | (User.email == user_data.email)    
    ).first()
    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="Username or email already exist")
    new_user = User(
        username=user_data.username,
        email=user_data.email,
        phone=user_data.phone,
        hashed_password=hash_password(user_data.password))
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@router.post("/login")
def login(user_data: UserLogin, db:Session=Depends(get_db)):
    user= db.query(User).filter(User.username == user_data.username).first()
    if not user or not verify_password(user_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
            headers={"www-Authenticate":"Bearer"})
    access_token = create_access_token(data={"sub": user.username})
    return{"access_token": access_token, "token_type": "bearer","user_id":user.id}

@router.delete("/delete_user/{user_id}")
def delete_user(user_id: int,db:Session =Depends(get_db)):

    #user = db.query(User).filter(User.id==user_id).first()
    #user_cameras= db.query(Cameras).filter(Cameras.user_id==user_id)
    
    db.delete(db.query(User).filter(User.id==user_id).first())
    #db.delete(db.query(Cameras).filter(Cameras.user_id==user_id).delete())
    db.commit()
    #raise HTTPException(status_code=200)
    return{"message":"Account deleted successfully"}
