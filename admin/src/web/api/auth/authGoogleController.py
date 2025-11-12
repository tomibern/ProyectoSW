# src/web/controllers/auth_google.py
from flask import Blueprint, redirect, request, session, url_for, jsonify
from src.core.google_client import google_client
from src.core.jwt_manager import jwt_manager
import os

bp = Blueprint('auth_google', __name__, url_prefix='/api/auth/google')


@bp.route('/login')
def login():
    """Inicia el flujo OAuth - Redirige a Google"""
    try:
        authorization_url, state = google_client.get_authorization_url()
        
        # Guardar state para validar callback
        session['oauth_state'] = state
        
        return redirect(authorization_url)
    except Exception:
        import traceback
        traceback.print_exc()
        frontend_url = google_client.frontend_url
        return redirect(f'{frontend_url}/login?error=config_error')

@bp.route('/callback')
def callback():
    """Google redirige aquí después de autorizar"""
    
    try:
        # Validar state
        state = session.get('oauth_state')
        if not state:
            frontend_url = google_client.frontend_url
            return redirect(f'{frontend_url}/login?error=invalid_state')
        
        # Intercambiar código por token
        credentials = google_client.exchange_code_for_token(request.url, state)
        
        # Obtener información del usuario
        user_info = google_client.get_user_info(credentials)
        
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
        print("ouath")
        # Guardar o actualizar usuario OAuth (maneja usuarios existentes automáticamente)
        user_id = OauthUser.save_or_update_oauth_user(user_info, credentials_data)
        print(f"Usuario guardado con ID: {user_id}")
        
        # Crear JWT tokens
        print("Creando JWT tokens...")
        access_token = jwt_manager.create_access_token(user_id)
        refresh_token = jwt_manager.create_refresh_token(user_id)
        print("Tokens creados")

        frontend_url = google_client.frontend_url
        redirect_url = f'{frontend_url}/auth/callback?access_token={access_token}&refresh_token={refresh_token}'
        print(f"Redirigiendo a: {redirect_url[:80]}...")
        
        # Devolver tokens al frontend (Vue)
        return redirect(redirect_url)
        
    except Exception:
        import traceback
        traceback.print_exc()  # Para debugging
        frontend_url = google_client.frontend_url
        return redirect(f'{frontend_url}/login?error=auth_failed')

@bp.route('/logout')
def logout():
    """Cerrar sesión"""
    session.clear()
    frontend_url = google_client.frontend_url
    return redirect(f'{frontend_url}/login')