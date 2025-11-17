"""Helpers para autenticación JWT"""
from functools import wraps
from flask import request, jsonify
from src.core.jwt_manager import jwt_manager


def jwt_required(f):
    """
    Decorador para proteger rutas que requieren autenticación JWT
    
    Uso:
        @bp.route('/protected')
        @jwt_required
        def protected_route(current_user_id):
            return jsonify({'message': f'Hello user {current_user_id}'})
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            # Obtener token del header Authorization
            auth_header = request.headers.get('Authorization')
            print(f"[JWT] Auth header: {auth_header[:50] if auth_header else 'None'}...")
            
            if not auth_header or not auth_header.startswith('Bearer '):
                print("[JWT] No token provided or invalid format")
                return jsonify({'error': 'No token provided'}), 401
            
            token = auth_header.split(' ')[1]
            print(f"[JWT] Token extracted: {token[:20]}...")
            
            # Verificar token y obtener user_id
            user_id = jwt_manager.verify_access_token(token)
            print(f"[JWT] Token verified, user_id: {user_id}")
            
            # Pasar user_id como primer argumento a la función decorada
            return f(user_id, *args, **kwargs)
        
        except ValueError as e:
            print(f"[JWT] ValueError: {e}")
            return jsonify({'error': str(e)}), 401
        
        except Exception as e:
            print(f"[JWT] Exception: {e}")
            return jsonify({'error': 'Token verification failed'}), 401
    
    return decorated_function



def get_current_user_id():
    """
    Obtener el user_id del token JWT actual
    
    Returns:
        int: user_id o None si no hay token válido
    """
    auth_header = request.headers.get('Authorization')
    
    if not auth_header or not auth_header.startswith('Bearer '):
        return None
    
    try:
        token = auth_header.split(' ')[1]
        user_id = jwt_manager.verify_access_token(token)
        return user_id
    except Exception:
        return None
