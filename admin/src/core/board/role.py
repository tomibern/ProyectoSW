from enum import Enum
from sqlalchemy import String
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
    
    name: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False
    )

    def __repr__(self):
        return f"<Role(id={self.id}, name='{self.name}')>"

    @classmethod
    def find_by_name(cls, name) -> Optional['Role']:
        """
        Busca un rol por su nombre.
        
        Args:
            name: El nombre del rol a buscar (puede ser str o RoleEnum)
            
        Returns:
            Optional[Role]: El rol encontrado o None si no existe
        """
        # Si es un enum, usar su value
        if isinstance(name, RoleEnum):
            search_name = name.value
        else:
            search_name = name
        
        return db.session.query(cls).filter_by(name=search_name).first()