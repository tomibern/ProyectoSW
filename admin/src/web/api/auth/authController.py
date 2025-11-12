"""Controlador de autenticación general (no OAuth)"""
from flask import Blueprint, request, jsonify
from src.core.jwt_manager import jwt_manager
from src.web.handlers.jwt_helpers import jwt_required

bp = Blueprint('auth_api', __name__, url_prefix='/api/auth')


@bp.route('/verify', methods=['POST'])
def verify_token():
    """
    Verificar si un token JWT es válido
    
    Headers:
        Authorization: Bearer <token>
        
    Returns:
        200: Token válido con user_id
        401: Token inválido o expirado
    """
    try:
        # Obtener token del header Authorization
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'error': 'No token provided'}), 401
        
        token = auth_header.split(' ')[1]
        
        # Verificar token
        user_id = jwt_manager.verify_access_token(token)
        
        return jsonify({
            'valid': True,
            'user_id': user_id
        }), 200
        
    except ValueError as e:
        return jsonify({
            'valid': False,
            'error': str(e)
        }), 401


@bp.route('/refresh', methods=['POST'])
def refresh_token():
    """
    Refrescar access token usando refresh token
    
    Body:
        {
            "refresh_token": "string"
        }
        
    Returns:
        200: Nuevo access token
        401: Refresh token inválido o expirado
    """
    try:
        data = request.get_json()
        refresh_token = data.get('refresh_token')
        
        if not refresh_token:
            return jsonify({'error': 'No refresh token provided'}), 401
        
        # Verificar refresh token
        user_id = jwt_manager.verify_refresh_token(refresh_token)
        
        # Crear nuevo access token
        new_access_token = jwt_manager.create_access_token(user_id)
        
        return jsonify({
            'access_token': new_access_token
        }), 200
        
    except ValueError as e:
        return jsonify({
            'error': str(e)
        }), 401


@bp.route('/me', methods=['GET'])
@jwt_required
def get_current_user(current_user_id):
    """
    Obtener información del usuario actual basado en el JWT token
    
    Headers:
        Authorization: Bearer <token>
        
    Returns:
        200: Información del usuario
        401: No autenticado
    """
    try:
        from src.core.board.user import User
        
        user = User.find_by_id(current_user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify({
            'id': user.id,
            'email': user.email,
            'name': user.name,
            'lastname': user.lastname,
            'avatar': user.avatar,
            'active': user.active,
            'created_at': user.fecha_creacion.isoformat() if user.fecha_creacion else None
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

