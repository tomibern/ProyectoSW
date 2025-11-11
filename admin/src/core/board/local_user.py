from .user import User, UserRegistration
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, String
from ..database import Base, db
from .role import Role, RoleEnum
from ..utils import hash_password, verify_password
from typing import Self, Optional

class LocalAuth(Base):
    """
    Tabla de autenticación local (por contraseña).
    Un usuario puede tener o no esta forma de autenticación.
    """
    __tablename__ = "local_auth"
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    
    # Relación con User
    user: Mapped[User] = relationship(User, backref="local_auth")

    def __repr__(self):
        return f"<LocalAuth(user_id={self.user_id})>"

    def check_password(self, password: str) -> bool:
        """Verifica si la contraseña es correcta"""
        return verify_password(password, self.password_hash)
    
    def update_password(self, new_password: str) -> Self:
        """Actualiza la contraseña"""
        self.password_hash = hash_password(new_password)
        db.session.commit()
        return self
    
    @classmethod
    def create(cls, user_id: int, password: str) -> Self:
        """
        Crea autenticación local para un usuario.
        
        Args:
            user_id: ID del usuario
            password: Contraseña en texto plano
        
        Returns:
            LocalAuth: Objeto de autenticación creado
        """
        local_auth = cls(
            user_id=user_id,
            password_hash=hash_password(password)
        )
        db.session.add(local_auth)
        db.session.commit()
        return local_auth
    
    @classmethod
    def exists_for_user(cls, user_id: int) -> bool:
        """Verifica si existe autenticación local para un usuario"""
        return db.session.query(cls).filter_by(user_id=user_id).first() is not None
    
    @classmethod
    def get_by_user_id(cls, user_id: int) -> Optional[Self]:
        """Obtiene la autenticación local de un usuario"""
        return db.session.query(cls).filter_by(user_id=user_id).first()
    
    @classmethod
    def delete_for_user(cls, user_id: int) -> bool:
        """Elimina la autenticación local de un usuario"""
        local_auth = cls.get_by_user_id(user_id)
        if local_auth:
            db.session.delete(local_auth)
            db.session.commit()
            return True
        return False

def create_user_with_password(user_data: UserRegistration, role: RoleEnum) -> User:
    """
    Crea un usuario con autenticación local (contraseña).
    
    Args:
        user_data: Datos del usuario (email, name, lastname, password)
        role: Rol a asignar
    
    Returns:
        User: Usuario creado con autenticación local
    """
    # Crear usuario base
    user = User.from_registration(user_data, role)
    
    # Agregar autenticación local
    LocalAuth.create(user.id, user_data.password)
    
    return user


def authenticate_local_user(email: str, password: str) -> Optional[User]:
    """
    Autentica un usuario por email y contraseña.
    
    Args:
        email: Email del usuario
        password: Contraseña en texto plano
    
    Returns:
        User si las credenciales son correctas, None en caso contrario
    """
    user = User.find_by_email(email)
    if not user:
        return None
    
    local_auth = LocalAuth.get_by_user_id(user.id)
    if not local_auth:
        return None
    
    if local_auth.check_password(password):
        return user
    
    return None
