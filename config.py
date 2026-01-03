import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret")
    SQLALCHEMY_DATABASE_URI = "sqlite:///iot.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

   
    UPLOAD_FOLDER = os.getenv("UPLOAD_FOLDER", os.path.join(BASE_DIR, "uploads"))

    
    UPLOAD_TOKEN = os.getenv("UPLOAD_TOKEN", "change_me_token")
    READ_TOKEN = os.getenv("READ_TOKEN", "read_token_change_me")

    MAX_CONTENT_LENGTH = 10 * 1024 * 1024  
