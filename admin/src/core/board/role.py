from enum import Enum
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column
from src.core.database import Base, db
from typing import Optional

class RoleEnum(str, Enum):
    ADMIN = "admin"
    PUBLIC_USER = "public_user"
    EDITOR = "editor"

class Role(Base):
    __tablename__ = "roles"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    
    name: Mapped[RoleEnum] = mapped_column(
        SQLEnum(RoleEnum, name="role_enum"),
        unique=True,
        nullable=False
    )

    def __repr__(self):
        return f"<Role(id={self.id}, name='{self.name.value}')>"

    @classmethod
    def find_by_name(cls, name) -> Optional['Role']:
        """
        Busca un rol por su nombre.
        
        Args:
            name: El nombre del rol a buscar (puede ser str o RoleEnum)
            
        Returns:
            Optional[Role]: El rol encontrado o None si no existe
        """
        # Si es un enum, usarlo directamente
        if isinstance(name, RoleEnum):
            return db.session.query(cls).filter_by(name=name).first()
        
        # Si es string, convertir a enum
        if isinstance(name, str):
            try:
                role_enum = RoleEnum(name)
                return db.session.query(cls).filter_by(name=role_enum).first()
            except ValueError:
                return None
        
        return None