from flask import Flask
from flask import render_template
# from web.handlers.error import error

def create_app(env='development', static_folder=""):
    app = Flask(__name__)

    @app.route('/')
    def home():
        return render_template('home.html')
    
    # app.register_error_handler(404, error.not_found)
    
    return app