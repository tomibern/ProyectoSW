"""Módulo para manejar JWT tokens"""
import jwt
import os
from datetime import datetime, timedelta, timezone
from typing import Dict, Optional

class JWTManager:
    """Gestor de tokens JWT"""
    
    def __init__(self, app=None):
        self.secret_key = None
        self.algorithm = "HS256"
        self.access_token_expires = timedelta(hours=1)  # 1 hora
        self.refresh_token_expires = timedelta(days=30)  # 30 días
        
        if app is not None:
            self.init_app(app)
    
    def init_app(self, app):
        """Inicializar con la aplicación Flask"""
        self.secret_key = app.config.get('JWT_SECRET_KEY')
        
        # Configuraciones opcionales
        access_hours = app.config.get('JWT_ACCESS_TOKEN_HOURS', 1)
        refresh_days = app.config.get('JWT_REFRESH_TOKEN_DAYS', 30)
        
        self.access_token_expires = timedelta(hours=access_hours)
        self.refresh_token_expires = timedelta(days=refresh_days)
    
    def create_access_token(self, user_id: int, additional_claims: Optional[Dict] = None) -> str:
        """
        Crear un token de acceso JWT
        
        Args:
            user_id: ID del usuario
            additional_claims: Claims adicionales opcionales
            
        Returns:
            Token JWT firmado
        """
        now = datetime.now(timezone.utc)
        payload = {
            'user_id': user_id,
            'exp': now + self.access_token_expires,
            'iat': now,
            'type': 'access'
        }
        
        if additional_claims:
            payload.update(additional_claims)
        
        token = jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
        return token
    
    def create_refresh_token(self, user_id: int) -> str:
        """
        Crear un token de refresco JWT
        
        Args:
            user_id: ID del usuario
            
        Returns:
            Token JWT firmado para refresh
        """
        now = datetime.now(timezone.utc)
        payload = {
            'user_id': user_id,
            'exp': now + self.refresh_token_expires,
            'iat': now,
            'type': 'refresh'
        }
        
        token = jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
        return token
    
    def decode_token(self, token: str) -> Dict:
        """
        Decodificar y verificar un token JWT
        
        Args:
            token: Token JWT a decodificar
            
        Returns:
            Payload del token decodificado
            
        Raises:
            jwt.ExpiredSignatureError: Si el token ha expirado
            jwt.InvalidTokenError: Si el token es inválido
        """
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except jwt.ExpiredSignatureError:
            raise ValueError("Token has expired")
        except jwt.InvalidTokenError:
            raise ValueError("Invalid token")
    
    def verify_access_token(self, token: str) -> int:
        """
        Verificar un token de acceso y obtener el user_id
        
        Args:
            token: Token de acceso
            
        Returns:
            user_id del token
            
        Raises:
            ValueError: Si el token es inválido o no es de tipo access
        """
        payload = self.decode_token(token)
        
        if payload.get('type') != 'access':
            raise ValueError("Not an access token")
        
        return payload.get('user_id')
    
    def verify_refresh_token(self, token: str) -> int:
        """
        Verificar un token de refresco y obtener el user_id
        
        Args:
            token: Token de refresco
            
        Returns:
            user_id del token
            
        Raises:
            ValueError: Si el token es inválido o no es de tipo refresh
        """
        payload = self.decode_token(token)
        
        if payload.get('type') != 'refresh':
            raise ValueError("Not a refresh token")
        
        return payload.get('user_id')

# Instancia global
jwt_manager = JWTManager()
