import os
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from ..web.config import config

class GoogleOAuthClient:
    """Cliente para manejar la autenticación OAuth con Google"""
    def __init__(self,app=None):
        self.client_config = None
        if app is not None:
            self.init_app(app)
    
    def init_app(self, app):
        # Permitir HTTP en desarrollo (solo para testing local)
        os.environ['OAUTHLIB_INSECURE_TRANSPORT'] = '1'
        
        self.client_id = app.config["GOOGLE_CLIENT_ID"]
        self.client_secret = app.config["GOOGLE_CLIENT_SECRET"]
        self.redirect_uri = app.config["GOOGLE_REDIRECT_URI"]
        self.frontend_url = app.config["FRONTEND_URL"]
        
        # Scopes de Google
        self.scopes = [
            'openid',
            'https://www.googleapis.com/auth/userinfo.email',
            'https://www.googleapis.com/auth/userinfo.profile'
        ]
        
        # Configuración del cliente
        self.client_config = {
            "web": {
                "client_id": self.client_id,
                "client_secret": self.client_secret,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
                "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs"
            }
        }
    
    def create_flow(self, state=None):
        """Crear flujo OAuth"""
        if not self.client_id or not self.client_secret:
            raise ValueError("Google OAuth credentials not configured. Check your environment variables.")
        
        flow = Flow.from_client_config(
            self.client_config,
            scopes=self.scopes,
            state=state
        )
        flow.redirect_uri = self.redirect_uri
        return flow
    
    def get_authorization_url(self):
        """Obtener URL de autorización"""
        flow = self.create_flow()
        authorization_url, state = flow.authorization_url(
            access_type='offline',
            include_granted_scopes='true'
        )
        return authorization_url, state
    
    def exchange_code_for_token(self, authorization_response, state):
        """Intercambiar código por token"""
        flow = self.create_flow(state)
        flow.fetch_token(authorization_response=authorization_response)
        return flow.credentials
    
    def get_user_info(self, credentials):
        """Obtener información del usuario"""
        creds = Credentials(
            token=credentials.token,
            refresh_token=credentials.refresh_token,
            token_uri=credentials.token_uri,
            client_id=credentials.client_id,
            client_secret=credentials.client_secret,
            scopes=credentials.scopes
        )
        
        service = build('oauth2', 'v2', credentials=creds)
        user_info = service.userinfo().get().execute()
        return user_info
    
    def refresh_token(self, refresh_token):
        """Refrescar token de acceso"""
        creds = Credentials(
            token=None,
            refresh_token=refresh_token,
            token_uri=self.client_config["web"]["token_uri"],
            client_id=self.client_id,
            client_secret=self.client_secret
        )
        
        from google.auth.transport.requests import Request
        creds.refresh(Request())
        return creds
    
    def get_config_info(self):
        """Obtener información de configuración (sin secrets)"""
        return {
            'client_id': self.client_id[:20] + '...' if self.client_id else None,
            'redirect_uri': self.redirect_uri,
            'scopes': self.scopes,
            'has_client_secret': bool(self.client_secret)
        }
#Instancia global
google_client= GoogleOAuthClient()