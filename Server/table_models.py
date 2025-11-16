from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from database import  Base
from sqlalchemy.sql import func

from sqlalchemy.orm import relationship

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    email = Column(String, nullable=False, unique=True, index=True )
    phone = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    #relationship to Cameras
    #cameras = relationship("Cameras", back_populates="owner",cascade="all, delete")

class Cameras(Base):
    __tablename__ ="cameras"
    id = Column(Integer, primary_key=True, index=True)
    cam_url = Column(String, unique=False, nullable=False)
    cam_name = Column(String, index=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    #foreign key to link to user
    user_id = Column(Integer,unique=False, nullable=False)
    #ForeignKey("users.id")
    #relationship to User
    # owner = relationship("User", back_populates="cameras")