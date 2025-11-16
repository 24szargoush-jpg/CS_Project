from fastapi import FastAPI
from database import Base, engine
from routers import auth_router, protected_router, camera_router ,camera_stream_router




app = FastAPI()

Base.metadata.create_all(bind=engine)

app.include_router(auth_router.router)
app.include_router(camera_router.router)

@app.get("/")
def root():
    return {"message":"server is running"}




#http://127.0.0.1:8000/
#uvicorn server:app --reload
#cd c:\Users\soren\CS_Project\Server
#.\venv\Scripts\activate
