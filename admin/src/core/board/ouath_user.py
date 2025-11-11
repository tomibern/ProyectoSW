from .user import User
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, DateTime, Integer, ForeignKey, Text
from datetime import datetime
from ..database import Base, db
import json
class OauthUser(User):
    __tablename__ = "oauth_users"
    id: Mapped[int] = mapped_column(ForeignKey("users.id"), primary_key=True)
    # ID del usuario en Google
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    
    # Tokens sin encriptar
    access_token: Mapped[str] = mapped_column(Text, nullable=False)
    refresh_token: Mapped[str | None] = mapped_column(Text, nullable=True)
    token_expiry: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    
    # Scopes concedidos
    granted_scopes: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON string
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    @classmethod
    def exist_user_id(cls, user_id: int) -> bool:
        """Verificar si existen credenciales para un usuario"""
        return db.session.query(cls).filter_by(user_id=user_id).first() is not None

    @classmethod
    def save_credentials(cls, user_id: int, new_credentials: dict):
        """Guardar credenciales"""
        # Serializar scopes
        scopes_json = json.dumps(new_credentials.get('scopes', []))
        
        # Buscar credenciales existentes
        actual_credentials = db.session.query(cls).filter_by(user_id=user_id).first()
        if actual_credentials:
            cls.update_data(actual_credentials, new_credentials, scopes_json)
        else:
            cls.create_credentials(new_credentials, user_id, scopes_json)

    @classmethod
    def update_data(cls, actual_credentials, new_credentials_data, scopes_json):
        actual_credentials.access_token = new_credentials_data['token']
        actual_credentials.refresh_token = new_credentials_data.get('refresh_token')
        actual_credentials.token_expiry = new_credentials_data.get('expiry')
        actual_credentials.granted_scopes = scopes_json
        actual_credentials.updated_at = datetime.now()
        db.session.commit()
    
    @classmethod 
    def create_credentials(cls, credentials, user_id, scopes_json):
        new_cred = cls(
            user_id=user_id,
            access_token=credentials['token'],
            refresh_token=credentials.get('refresh_token'),
            token_expiry=credentials.get('expiry'),
            granted_scopes=scopes_json
        )
        db.session.add(new_cred)
        db.session.commit()

    @classmethod
    def get_credentials(cls, user_id: int):
        """Obtener credenciales"""
        
        cred = db.session.query(cls).filter_by(user_id=user_id).first()
        
        if not cred:
            return None
        
        # Deserializar scopes
        scopes = json.loads(cred.granted_scopes) if cred.granted_scopes else []
        
        return {
            'token': cred.access_token,
            'refresh_token': cred.refresh_token,
            'expiry': cred.token_expiry,
            'scopes': scopes
        }
    
    @classmethod
    def delete_credentials(cls, user_id: int):
        """Eliminar credenciales (logout)"""
        
        db.session.query(cls).filter_by(user_id=user_id).delete()
        db.session.commit()