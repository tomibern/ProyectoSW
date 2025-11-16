from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, DateTime, Integer, ForeignKey, Text
from datetime import datetime
from ..database import Base, db
from typing import Optional, Self
import json
from .user import User
class OauthUser(Base):
    __tablename__ = "oauth_users"
    id: Mapped[int] = mapped_column(ForeignKey("users.id"), primary_key=True)
    email: Mapped[str] = mapped_column(ForeignKey("users.email"), unique=True)
    # Tokens sin encriptar
    access_token: Mapped[str] = mapped_column(Text, nullable=False)
    refresh_token: Mapped[str | None] = mapped_column(Text, nullable=True)
    token_expiry: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    
    # Scopes concedidos
    granted_scopes: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON string
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    # Relaciones
    usuario: Mapped["User"] = relationship("User", foreign_keys=[id], back_populates="oauth_user")
    favoritos: Mapped[list["Favorito"]] = relationship(
        "Favorito",
        foreign_keys="Favorito.user_id",
        primaryjoin="OauthUser.id==Favorito.user_id",
        back_populates="usuario",
        cascade="all, delete-orphan"
    )
    resenas: Mapped[list["Resena"]] = relationship(
        "Resena",
        foreign_keys="Resena.usuario_id",
        primaryjoin="OauthUser.id==Resena.usuario_id",
        back_populates="usuario",
        cascade="all, delete-orphan"
    )

    @property
    def name(self) -> str:
        return self.usuario.name
    
    @property
    def lastname(self) -> str:
        return self.usuario.lastname
    

    @classmethod
    def exist_user_id(cls, user_id: int) -> bool:
        """Verificar si existen credenciales para un usuario"""
        return db.session.query(cls).filter_by(id=user_id).first() is not None
    
    @classmethod
    def save_or_update_oauth_user(cls, user_info: dict, credentials: dict) -> int:
        """
        Maneja el flujo completo de OAuth:
        - Si el usuario existe (por email), asocia las credenciales OAuth
        - Si no existe, crea un nuevo usuario y sus credenciales OAuth
        
        Returns:
            int: user_id del usuario (existente o nuevo)
        """
        email = user_info['email']
        scopes_json = json.dumps(credentials.get('scopes', []))
        
        # Verificar si ya existe un OAuthUser con este email
        existing_oauth = cls.find_by_email(email)
        
        if existing_oauth:
            # Actualizar credenciales existentes
            cls.update_data(existing_oauth, credentials, scopes_json)
            return existing_oauth.id
        else:
            # Crear nuevas credenciales (esto maneja usuario existente vs nuevo)
            return cls.create_credentials(credentials, user_info, scopes_json)

    @classmethod
    def find_by_email(cls, email: str) -> Optional[Self]:
        return db.session.query(cls).filter_by(email=email).first()
    
    @classmethod
    def find_by_id(cls, id: int) -> Optional[Self]:
        return db.session.query(cls).filter_by(id=id).first()
    
    @classmethod
    def has_oauth_credentials(cls, email: str) -> bool:
        """Verificar si un usuario tiene credenciales OAuth por email"""
        return cls.find_by_email(email) is not None

    @classmethod
    def update_data(cls, actual_credentials, new_credentials_data, scopes_json):
        actual_credentials.access_token = new_credentials_data['token']
        actual_credentials.refresh_token = new_credentials_data.get('refresh_token')
        actual_credentials.token_expiry = new_credentials_data.get('expiry')
        actual_credentials.granted_scopes = scopes_json
        actual_credentials.updated_at = datetime.now()
        db.session.commit()
    
    @classmethod 
    def create_credentials(cls, credentials, user_info, scopes_json):
        """Crear credenciales OAuth para un usuario existente o nuevo"""
        email = user_info['email']
        
        # Usar el método from_oauth que maneja usuarios existentes correctamente
        user = User.from_oauth(user_info)
        
        # Crear credenciales OAuth
        new_cred = cls(
            id=user.id,  # Usar el ID del usuario como primary key
            email=email,
            access_token=credentials['token'],
            refresh_token=credentials.get('refresh_token'),
            token_expiry=credentials.get('expiry'),
            granted_scopes=scopes_json
        )
        db.session.add(new_cred)
        db.session.commit()
        
        return user.id

    @classmethod
    def get_credentials(cls, user_id: int):
        """Obtener credenciales"""
        
        cred = db.session.query(cls).filter_by(id=user_id).first()
        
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
        
        db.session.query(cls).filter_by(id=user_id).delete()
        db.session.commit()