from pydantic import BaseModel, ConfigDict
from datetime import datetime
#schema for signup (erite into database)
class UserCreate(BaseModel):
    username : str
    password : str
    email : str 
    phone : str
#schema for showing users infomations (output)
class UserResponse(BaseModel):
    id : int
    username : str
    email : str
    phone : str
    created_at: datetime
    
    model_config = ConfigDict(from_attributes = True) # pydantic schema to sqlaichemy modle
#schema for login (read from database)
class UserLogin(BaseModel):
    username: str
    password: str
#schma for user's cameras
class CameraResponse(BaseModel):
    id: int
    cam_url: str
    cam_name: str
    user_id: int
   
    created_at: datetime
    model_config = ConfigDict(from_attributes = True)


class CameraCreate(BaseModel):
    cam_name: str
    cam_url: str
    user_id: int
   

class UserInDB(BaseModel):
    id: int
    model_config = ConfigDict(from_attributes = True)