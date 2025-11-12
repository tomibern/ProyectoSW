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
        return redirect(url_for('home'))

@bp.route('/callback')
def callback():
    """Google redirige aquí después de autorizar"""
    
    try:
        # Validar state
        state = session.get('oauth_state')
        if not state:
            return redirect(url_for('home'))
        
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
        
        # Crear JWT tokens
        access_token = jwt_manager.create_access_token(user_id)
        refresh_token = jwt_manager.create_refresh_token(user_id)
        
        # Guardar user_id en sesión (opcional, ahora usamos JWT)
        session['user_id'] = user_id
        
        frontend_url = google_client.frontend_url
        # Devolver tokens al frontend (Vue)
        return redirect(f'{frontend_url}/#/auth/callback?access_token={access_token}&refresh_token={refresh_token}')
        
    except Exception:
        import traceback
        traceback.print_exc()  # Para debugging
        return redirect(url_for('home'))

@bp.route('/logout')
def logout():
    """Cerrar sesión"""
    session.clear()
    return redirect('http://localhost:5173/#/login')