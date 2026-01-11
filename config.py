import os

class Config:
    FLASK_ENV = os.getenv("FLASK_ENV", "production")
    SECRET_KEY = os.getenv("SECRET_KEY", "dev")

    
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///iot.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    
    READ_TOKEN = os.getenv("READ_TOKEN", "read_token_change_me")
    UPLOAD_TOKEN = os.getenv("UPLOAD_TOKEN", "change_me_token")

   
    PUBNUB_PUBLISH_KEY = os.getenv("PUBNUB_PUBLISH_KEY")
    PUBNUB_SUBSCRIBE_KEY = os.getenv("PUBNUB_SUBSCRIBE_KEY")
    PUBNUB_SECRET_KEY = os.getenv("PUBNUB_SECRET_KEY")

    UPLOAD_FOLDER = os.getenv("UPLOAD_FOLDER", "/var/www/iot-security-web/uploads")
    MAX_UPLOAD_MB = int(os.getenv("MAX_UPLOAD_MB", "10"))
    DEVICE_ID = os.getenv("DEVICE_ID", "pi01")

