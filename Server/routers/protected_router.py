from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordBearer
from utils.security import decode_access_token
from database import get_db
from table_models import User

oauth2_schema = OAuth2PasswordBearer(tokenUrl="/auth/login")

def got_current_user(token: str = Depends(oauth2_schema), db: Session=Depends(get_db)):
    username = decode_access_token(token)
    if username is None:
        raise HTTPException(status_code=401, detail="invalid or expired token")
    
    user = db.query(User).filter(User.username == username).first()
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    
    return user

router = APIRouter(
    prefix="/protected",
    tags=["protected"]
)

@router.get("/me")
def read_profile(current_user : User = Depends(got_current_user)):
    return{"username":current_user, "email": current_user}