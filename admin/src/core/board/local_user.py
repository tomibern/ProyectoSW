from .user import User, UserRegistration
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, String
from ..database import Base, db
from .role import Role, RoleEnum
from ..utils import hash_password, verify_password
from typing import Self, Optional

class LocalUser(Base):
    """
    Tabla de autenticación local (por contraseña).
    Un usuario puede tener o no esta forma de autenticación.
    """
    __tablename__ = "local_user"
    
    id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    email: Mapped[str] = mapped_column(unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    
    # Relación con User - especificar foreign_keys para evitar ambigüedad
    user: Mapped[User] = relationship(User, backref="local_user", foreign_keys=[id])

    def __repr__(self):
        return f"<LocalAuth(id={self.id})>"
    
    def check_password(self, password: str) -> bool:
        """Verifica si la contraseña es correcta"""
        return verify_password(password, self.password_hash)
    
    def update_password(self, new_password: str) -> Self:
        """Actualiza la contraseña"""
        self.password_hash = hash_password(new_password)
        db.session.commit()
        return self
    
    @classmethod
    def find_by_email(cls,email:str) -> Optional[Self]:
        return db.session.query(cls).filter_by(email=email).first()
    
    @classmethod
    def create(cls, id: int, email: str, password: str) -> Self:
        """
        Crea autenticación local para un usuario.
        
        Args:
            id: ID del usuario
            email: Email del usuario
            password: Contraseña en texto plano
        
        Returns:
            LocalAuth: Objeto de autenticación creado
        """
        local_user = cls(
            id=id,
            email=email,
            password_hash=hash_password(password)
        )
        db.session.add(local_user)
        db.session.commit()
        return local_user
    
    @classmethod
    def exists_for_user(cls, id: int) -> bool:
        """Verifica si existe autenticación local para un usuario"""
        return db.session.query(cls).filter_by(id=id).first() is not None
    
    @classmethod
    def get_by_user_id(cls, id: int) -> Optional[Self]:
        """Obtiene la autenticación local de un usuario"""
        return db.session.query(cls).filter_by(id=id).first()
    
    @classmethod
    def delete_for_user(cls, id: int) -> bool:
        """Elimina la autenticación local de un usuario"""
        local_user = cls.get_by_user_id(id)
        if local_user:
            db.session.delete(local_user)
            db.session.commit()
            return True
        return False

    @classmethod
    # Funciones auxiliares para mantener compatibilidad
    def create_user_with_password(cls,user_data: UserRegistration, role: RoleEnum) -> User:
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
        
        print('telas edjava')
        # Agregar autenticación local
        LocalUser.create(user.id, user.email, user_data.password)
        
        return user

