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
        # Obtener token del header Authorization
        auth_header = request.headers.get('Authorization')
        print(f"[jwt_required] Header recibido: {auth_header}")

        if not auth_header:
            return jsonify({'error': 'No authorization header'}), 401
        
        if not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Invalid authorization header format'}), 401
        
        try:
            token = auth_header.split(' ')[1]
            user_id = jwt_manager.verify_access_token(token)
            
            # Pasar el user_id como argumento a la función
            return f(current_user_id=user_id, *args, **kwargs)
            
        except ValueError as e:
            return jsonify({'error': str(e)}), 401
        except Exception as e:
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
