#Handles DB connection and session

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
#database URL
DATABASE_URL = "sqlite:///./users.db"
#engine
engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False})
#session
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
#base class for FastAPI routes 
Base = declarative_base()
#dependency for FastAPI routes
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()



        