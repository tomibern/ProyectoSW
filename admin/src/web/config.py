import os
from os import environ

class Config:

    TESTING = False
    SECRET_KEY = 'clave_super_secreta'
    FLASK_SESSION_TYPE = 'filesystem'



class ProductionConfig(Config):      
       SQLALCHEMY_ENGINES = {
           "default": environ.get("DATABASE_URL")
       }



class DevelopmentConfig(Config):
      DB_USERS = environ.get("DB_USER")
      DB_PASSWORD = environ.get("DB_PASSWORD")
      DB_HOST = environ.get("DB_HOST")
      DB_PORT = environ.get("DB_PORT")
      DB_NAME =  environ.get("DB_NAME")
      DB_SCHEME = environ.get("DB_SCHEME")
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