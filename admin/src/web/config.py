import os
from os import environ

class Config:
    GOOGLE_CLIENT_ID = environ.get("GOOGLE_CLIENT_ID") 
    GOOGLE_CLIENT_SECRET = environ.get("GOOGLE_CLIENT_SECRET")
    TESTING = False
    SECRET_KEY = 'clave_super_secreta'
    SESSION_TYPE = 'filesystem'
    SQLALCHEMY_ENGINE_OPTIONS = {
         "pool_size": 10,
         "pool_recycle": 60,
         "pool_pre_ping": True
    }


class ProductionConfig(Config):   
    GOOGLE_REDIRECT_URI = "https://admin-grupo42.proyecto2025.linti.unlp.edu.ar/api/auth/google/callback"
    JWT_SECRET_KEY = "clave_muy_secreta"
    FRONTEND_URL = environ.get("FRONTEND_URL", "https://grupo42.proyecto2025.linti.unlp.edu.ar/api/auth/google/callback")

    MINIO_SERVER = environ.get("MINIO_SERVER")
    MINIO_UPLOAD_FOLDER = "public"
    MINIO_ACCESS_KEY = environ.get("MINIO_ACCESS_KEY")
    MINIO_SECRET_KEY = environ.get("MINIO_SECRET_KEY")
    MINIO_SECURE = True
    MINIO_BUCKET = "grupo42" 
    SQLALCHEMY_ENGINES = {
        "default": "postgresql://grupo42:VbFMwZl43cYEFUA8AU3E@127.0.0.1:5432/grupo42"
    }


class DevelopmentConfig(Config):
    JWT_SECRET_KEY = "default_key_dev"
    FRONTEND_URL = "http://localhost:5173"

    MINIO_SERVER = "localhost:9000"
    MINIO_UPLOAD_FOLDER = "public"
    MINIO_ACCESS_KEY = "minioadmin"
    MINIO_SECRET_KEY = "minioadmin"
    MINIO_SECURE = False
    MINIO_BUCKET = "grupo42"
    
    GOOGLE_REDIRECT_URI = "http://localhost:5000/api/auth/google/callback"
    DB_USERS = environ.get("DB_USER", "postgres")       
    DB_PASSWORD = environ.get("DB_PASSWORD") 
    DB_HOST = environ.get("DB_HOST", "localhost")      
    DB_PORT = environ.get("DB_PORT", "5432")            
    DB_NAME = environ.get("DB_NAME", "grupo42")         
    DB_SCHEME = environ.get("DB_SCHEME", "postgresql+psycopg2")  
    SQLALCHEMY_ENGINES = {
           "default": f"{DB_SCHEME}://{DB_USERS}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    }
    



class TestingConfig(Config):
    TESTING = True



config = {
    'production': ProductionConfig,
    'development': DevelopmentConfig,   
    'testing': TestingConfig
}