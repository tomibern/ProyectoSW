from ..database import Base 
from sqlalchemy.orm import Mapped, mapped_column, ForeignKey
from .role import Role 

class User(Base):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(unique=True, nullable=False)
    lastname: Mapped[str] = mapped_column(nullable=False)
    email: Mapped[str] = mapped_column(unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(nullable=False)
    active: Mapped[bool] = mapped_column(default=True, nullable=False)
    role_id:Mapped[int] = mapped_column( ForeignKey("roles.id"), nullable=False) 
    system_admin: Mapped[bool]= mapped_column(default=False, nullable=False) # e.g., 'admin', 'moderator', 'user'

    def __repr__(self):
        return f"<User(id={self.id}, name='{self.name}', email='{self.email}', role_id={self.role_id})>"
