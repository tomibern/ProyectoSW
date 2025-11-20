from flask import Flask, render_template
from .handlers import error
from .handlers import auth
from .config import config
from ..core import database
from ..core.google_client import google_client
from ..core.jwt_manager import jwt_manager
from .controllers.user import bp as user_bp
from .controllers.auth import bp as auth_bp
from .controllers.tag import bp as tag_bp
from .api.auth.authGoogleController import bp as google_auth_bp
from .controllers.sitiosHistoricosController import bp as sitios_bp
from .controllers.resenas import bp as resenas_bp
from src.core.session import init_session
from src.web.handlers.auth import has_permission
from src.web import helpers
from .api.sitios.sitios import sitios_api as sitios_api_bp
from .api.sitios.resenas import resenas_api as resenas_api_bp

from src.web.controllers.adminController import bp as admin_bp
from src.core.session import init_session
from .handlers.maintenance import maintenance_required
from flask_cors import CORS

from .api.auth.authController import bp as auth_api_bp
from .api.profile import profile_api as profile_api_bp

from .storage import storage    

def create_app(env='development', static_folder="../../static"):
    app = Flask(__name__, static_folder=static_folder)
    app.config.from_object(config[env])

    #///// Initialize database /////
    database.init_app(app)
    google_client.init_app(app)
    # Inicializar JWT manager
    jwt_manager.init_app(app)

    init_session(app)

    # Configurar CORS con los orígenes permitidos según el entorno
    allowed_origins = ["http://localhost:5173", "http://localhost:3000"]
    if env == 'production':
        allowed_origins.append(app.config['FRONTEND_URL'])
    
    CORS(app, 
         supports_credentials=True,
         resources={r"/api/*": {
             "origins": allowed_origins,
             "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
             "allow_headers": ["Content-Type", "Authorization"]
         }})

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
    
    @maintenance_required
    @app.route('/perfil')
    def perfil():
        return render_template('user/profile.html')

    #////Register blueprints/////
    app.register_blueprint(user_bp)
    app.register_blueprint(sitios_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(tag_bp)
    app.register_blueprint(resenas_bp)
    app.register_blueprint(admin_bp)

    #API
    app.register_blueprint(auth_api_bp, url_prefix='/api/auth')
    app.register_blueprint(sitios_api_bp, url_prefix='/api/sites')
    app.register_blueprint(resenas_api_bp, url_prefix='/api')
    app.register_blueprint(profile_api_bp, url_prefix='/api')
    app.register_blueprint(google_auth_bp, name='auth_google_api')

    #///// manejo de errores /////
    app.register_error_handler(404, error.not_found)
    app.register_error_handler(401, error.unauthorized)
    app.register_error_handler(500, error.internal_error)
    app.register_error_handler(403, error.forbidden)

    #Registrar funciones globales#
    app.jinja_env.globals["is_authenticated"]=auth.is_authenticated
    app.jinja_env.globals["has_permission"]=auth.has_permission
    app.jinja_env.globals["avatar_url"]=helpers.avatar_url

    #Register commands
    @app.cli.command("reset-db")
    def reset_db():
        database.reset_db()


    @app.cli.command("create-default")
    def create_default():
        from ..core.board import create_default_roles
        create_default_roles()
        print("✓ Roles creados exitosamente")
        
        # 2. Sincronizar permisos del sistema
        from ..core.board.permissions import Permission
        Permission.sync_permissions(database.db.session)
        print("✓ Permisos sincronizados exitosamente")
        
        # 3. Crear flags por defecto
        from ..core.board import create_default_flags
        create_default_flags()
        print("Default flags created successfully!")
        from ..core.board import assign_all_permissions_to_admin
        assign_all_permissions_to_admin()
        print("Permissions assigned to roles successfully!")

    return app