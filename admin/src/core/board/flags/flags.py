from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey
from enum import Enum
from sqlalchemy.orm import relationship, Mapped, mapped_column
from datetime import datetime
from src.core.database import Base, db
from src.core.board.user import User

class FlagEnum(str, Enum):
    ADMIN_MAINTENANCE_MODE = "admin_maintenance_mode"
    PORTAL_PUBLIC_MODE = "portal_public_mode"
    REVIEWS_ENABLED = "reviews_enabled"

class MessageEnum(str, Enum):
    MAINTENANCE_MODE = "El sistema está en modo mantenimiento. Por favor, vuelva más tarde."
    PORTAL_PRIVATE_MODE = "El portal está en modo privado. Solo usuarios registrados pueden acceder."
    REVIEWS_DISABLED = "La funcionalidad de reseñas está deshabilitada temporalmente."


DEFAULT_MESSAGES = {
    FlagEnum.ADMIN_MAINTENANCE_MODE: MessageEnum.MAINTENANCE_MODE.value,
    FlagEnum.PORTAL_PUBLIC_MODE: MessageEnum.PORTAL_PRIVATE_MODE.value,
    FlagEnum.REVIEWS_ENABLED: MessageEnum.REVIEWS_DISABLED.value
}


class Flag(Base):
    __tablename__ = "flags"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)              
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False) 
    value: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)  
    message: Mapped[str] = mapped_column(String(255), nullable=True)
    last_modified: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    modified_by_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=True)
    modified_by: Mapped["User"] = relationship("User")     


    @classmethod
    def is_active(cls, flag_name: str) -> bool:
        """
        Consulta si una flag específica está activa (ON).
        
        Args:
            flag_name (str): Nombre de la flag a consultar
        
        Returns:
            bool: True si la flag existe y está activada, False en caso contrario
        """
        flag = db.session.query(cls).filter_by(name=flag_name).first()
        if flag:
            return flag.value
        return False
