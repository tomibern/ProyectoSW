class Config:

    TESTING = False
    FLASK_SECRET_KEY = 'your_secret_key'
    FLASK_SESSION_TYPE = 'filesystem'



class productionConfig(Config):      
       pass



class developmentConfig(Config):
      pass



class testingConfig(Config):
    TESTING = True



config = {
    'production': productionConfig,
    'development': developmentConfig,   
    'testing': testingConfig
}