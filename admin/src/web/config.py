import os
from os import environ

class Config:

    TESTING = False
    SECRET_KEY = 'clave_super_secreta'
    SESSION_TYPE = 'filesystem'
    SQLALCHEMY_ENGINE_OPTIONS = {
         "pool_size": 10,
         "pool_recycle": 60,
         "pool_pre_ping": True
    }


class ProductionConfig(Config):   
       MINIO_SERVER = environ.get("MINIO_SERVER")
       MINIO_UPLOAD_FOLDER = "public"
       MINIO_ACCESS_KEY = environ.get("MINIO_ACCESS_KEY")
       MINIO_SECRET_KEY = environ.get("MINIO_SECRET_KEY")
       MINIO_SECURE = True
       MINIO_BUCKET = "grupo42" 
       SQLALCHEMY_ENGINES = {
           "default": environ.get("DATABASE_URL")
       }


class DevelopmentConfig(Config):
    MINIO_SERVER = "localhost:9000"
    MINIO_UPLOAD_FOLDER = "public"
    MINIO_ACCESS_KEY = "jyGEK6btxDtKLG6yP5PN"
    MINIO_SECRET_KEY = "pWOcDo64gbQgoH9UyjoGfgMAFOh7pDcqkIuIKkkR"
    MINIO_SECURE = False
    MINIO_BUCKET = "grupo42"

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