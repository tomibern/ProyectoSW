from enum import Enum
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column
from src.core.database import Base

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