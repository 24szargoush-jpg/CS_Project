#for JWT generate/verify
from passlib.context import CryptContext

#from passlib.context import JWTError, jwt
from datetime import datetime, timedelta
from typing import Optional

from jose import jwt 
from jose.exceptions import JWKError 

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from database import get_db
from table_models import User
from schemas.schemas import UserInDB

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
#hashes password
def hash_password(password: str) -> str:
    
    return pwd_context.hash(password)
#verifies the password against its hash
def verify_password(plain_password, hashed_password) -> bool:
    
    return pwd_context.verify(plain_password, hashed_password)


SECRET_KEY ="SOURENA_CS_PROJECT"
ALGORITHM="HS256"
ACCESS_TOKEN_EXPIRE_MINUTES=10
#creates a token
def create_access_token(data: dict, expires_delta:Optional[timedelta] = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt
#verifyies a token
def decode_access_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithm=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            return username
    except JWKError:
        return None
    
auth2_scheme= OAuth2PasswordBearer(tokenUrl="/auth/login")
def get_current_user(token:str = Depends(auth2_scheme), db: Session=Depends(get_db)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid token or expired token", headers={"www-Authenticate":"Bearer"}) 
    except JWKError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid token or expired token", headers={"www-Authenticate":"Bearer"})
    #user = db.query(User).filter(User.username==username).first()
    #if user is None:
    #    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="user not found")
    db_user= db.query(User).filter(User.username== username).first()
    if db_user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="user not found")
    return UserInDB.model_validate(db_user)
