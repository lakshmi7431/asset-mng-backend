from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
# from settings import *
# import os

load_dotenv()


DATABASE_URL = "mysql+pymysql://root:your_password@localhost:3306/assetm"
#DATABASE_URL = "mysql+pymysql://root:Lakshmi123%40@localhost:3306/todo_db"

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,              
    pool_recycle=1800,           
    isolation_level="READ COMMITTED",
    pool_size=40,                  
    pool_timeout=10,                 
    max_overflow=5,                  
)


SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False   
)


def get_db():
    """
    FastAPI dependency
    Usage: db: Session = Depends(get_db)
    """
    db = SessionLocal()
    
    try:
        yield db
    finally:
        db.close()


   
# from passlib.context import CryptContext
# pwd = CryptContext(schemes=["argon2"], deprecated="auto")
# print(pwd.hash("sa1"))
