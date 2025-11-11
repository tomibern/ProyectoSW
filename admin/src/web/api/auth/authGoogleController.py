# src/web/controllers/auth_google.py
from flask import Blueprint, redirect, request, session, url_for
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
import os

bp = Blueprint('auth_google', __name__, url_prefix='/auth/google')


SCOPES = [
    'openid',
    'https://www.googleapis.com/auth/userinfo.email',
    'https://www.googleapis.com/auth/userinfo.profile'
]

def create_flow():
    return Flow.from_client_secrets_file(
        'client_secret.json', 
        scopes=SCOPES,
        redirect_uri='http://localhost:5000/auth/google/callback',
    )

def create_flow_with_state(state):
    return Flow.from_client_secrets_file(
        'client_secret.json',
        scopes=SCOPES,
        state=state
    )

@bp.route('/login')
def login():
    """Inicia el flujo OAuth - Redirige a Google"""
    flow = create_flow()
    authorization_url, state = flow.authorization_url(
        access_type='offline',
        include_granted_scopes='true'
    )
    
    # Guardar state para validar callback
    session['oauth_state'] = state
    
    return redirect(authorization_url)

@bp.route('/callback')
def callback():
    """Google redirige aquí después de autorizar"""
    try:
        # Validar state
        state = session.get('oauth_state')
        
        flow = create_flow_with_state(state)
        
        flow.fetch_token(authorization_response=request.url)
        
        # Obtener credenciales
        credentials = flow.credentials
        
        # Obtener info del usuario
        from google.oauth2.credentials import Credentials
        creds = Credentials(token=credentials.token)

        creds = session['credentials']

        service = build('oauth2', 'v2', credentials=creds)
        user_info = service.userinfo().get().execute()
        
        # user_info contiene:
        # {
        #   'id': '1234567890123456789',  ← ID del usuario en Google
        #   'email': 'usuario@gmail.com',
        #   'verified_email': True,
        #   'name': 'Juan Pérez',
        #   'given_name': 'Juan',
        #   'family_name': 'Pérez',
        #   'picture': 'https://lh3.googleusercontent.com/...'
        # }
        
        # Crear o actualizar OAuthUser
        from src.core.board.ouath_user import OauthUser
        
        # Preparar datos de credenciales
        credentials_data = {
            'token': credentials.token,
            'refresh_token': credentials.refresh_token,
            'expiry': credentials.expiry,
            'scopes': credentials.granted_scopes
        }
        
        # Guardar o actualizar usuario OAuth (maneja usuarios existentes automáticamente)
        user_id = OauthUser.save_or_update_oauth_user(user_info, credentials_data)
        
        # Obtener el usuario para la sesión
        from src.core.board.user import User
        user = User.find_by_id(user_id)
        
        # Crear sesión Flask
        session['user_id'] = user.id
        session['email'] = user.email
        
        # O generar JWT para Vue
        from flask_jwt_extended import create_access_token
        access_token = create_access_token(identity=user.id)
        
        # Redirigir a Vue con token
        frontend_url = 'http://localhost:5173'
        return redirect(f'{frontend_url}/#/auth/callback?token={access_token}')
        
    except Exception as e:
        return redirect(f'{frontend_url}/#/login?error=auth_failed')

@bp.route('/logout')
def logout():
    """Cerrar sesión"""
    session.clear()
    return redirect('http://localhost:5173/#/login')