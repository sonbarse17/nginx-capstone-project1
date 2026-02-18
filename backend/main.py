from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import sessionmaker, Session, declarative_base
from pydantic import BaseModel
import os

# Database configuration
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@localhost:5432/dbname")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Models
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    email = Column(String, unique=True, index=True)

from contextlib import asynccontextmanager
import time
from sqlalchemy.exc import OperationalError

import asyncio

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Retry connecting to DB on startup - wait up to 30s
    max_retries = 15
    retry_wait = 2
    for i in range(max_retries):
        try:
            # Run blocking DB creation in threadpool to not block event loop
            await asyncio.to_thread(Base.metadata.create_all, bind=engine)
            print("Database connected and tables created.")
            break
        except OperationalError as e:
            print(f"Database connection failed (attempt {i+1}/{max_retries}): {e}")
            if i == max_retries - 1:
                # Last attempt failed, raise error
                raise e
            await asyncio.sleep(retry_wait)
    yield

# App initialization with lifespan
app = FastAPI(lifespan=lifespan)

# Pydantic Schemas
class UserCreate(BaseModel):
    name: str
    email: str

class UserResponse(UserCreate):
    id: int
    class Config:
        from_attributes = True



# CORS configuration
# When running behind Nginx, CORS is less critical if only accessed via reverse proxy from same origin (localhost:80),
# but good for safety if backend accessed directly via port 8000.
origins = [
    "http://localhost",
    "http://localhost:80",
    "http://localhost:5173", # Dev
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allow all for dev simplicity
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Keep API at root or prefix?
# Nginx is proxying /users/ -> /users/
# So backend needs to serve /users/.

@app.get("/")
def read_root():
    return {"message": "Hello from FastAPI Backend!"}

@app.post("/users/", response_model=UserResponse)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    db_user = User(name=user.name, email=user.email)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@app.get("/users/", response_model=list[UserResponse])
def read_users(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    users = db.query(User).offset(skip).limit(limit).all()
    return users
