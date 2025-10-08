from flask import Flask, render_template
from .handlers import error
from .handlers import auth
from .config import config
from ..core import database
from .controllers.user import bp as user_bp
from .controllers.sitiosHistoricosController import bp as sitios_bp
from .controllers.user import bp as user_bp
from .controllers.auth import bp as auth_bp
from ..core.session import init_session

from src.web.controllers.adminController import bp as admin_bp
from src.core.session import init_session
from .handlers.maintenance import maintenance_required

def create_app(env='development', static_folder="../../static"):
    app = Flask(__name__, static_folder=static_folder)
    app.config.from_object(config[env])

    #///// Initialize database /////
    database.init_app(app)

    init_session(app)

    @app.route('/')
    @maintenance_required
    def home():
        return render_template('home.html')
    
    
    #/// Endpoints del panel lateral /////
    # @app.route('/sitios')
    # def gestion_sitios():
    #     return render_template('sitiosHistoricos/home.html')
    @app.route('/sitios')
    @maintenance_required
    def gestion_sitios():
        return 

    @app.route('/validar_propuestas')
    @maintenance_required
    def validar_propuestas():
        return render_template('')

    @app.route('/moderacion_reseñas')
    @maintenance_required
    def moderacion_resenas():
        return render_template('')

    @app.route('/gestion_usuarios')
    @maintenance_required
    def gestion_usuarios():
        return render_template('')



    #////Endpoints del menú de usuario/////
    @app.route('/logout')
    def logout():
        #Para cierre de sesion
        return render_template('')
    

    #////Register blueprints/////
    app.register_blueprint(user_bp)
    app.register_blueprint(sitios_bp)
    app.register_blueprint(auth_bp)

    app.register_blueprint(admin_bp)

    #///// manejo de errores /////
    app.register_error_handler(404, error.not_found)
    app.register_error_handler(401, error.unauthorized)
    app.register_error_handler(500, error.internal_error)

    #Registrar funciones globales#
    app.jinja_env.globals["is_authenticated"]=auth.is_authenticated
    #Register commands
    @app.cli.command("reset-db")
    def reset_db():
        database.reset_db()


    @app.cli.command("ccreate-defect")
    def create_default():
        from ..core.board import create_default_roles
        create_default_roles()
        print("Default roles created successfully!")
        from ..core.board import create_default_flags
        create_default_flags()
        print("Default flags created successfully!")
    
    @app.cli.command("create-roles")
    def create_roles():
        from ..core.board import create_default_roles
        create_default_roles()
        print("Default roles created successfully!")
    
    @app.cli.command("create-flags")
    def create_flags():
        from ..core.board import create_default_flags
        create_default_flags()
        print("Default flags created successfully!")
    

    return app