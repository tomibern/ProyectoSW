from datetime import datetime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Enum, ForeignKey
from src.core.database import Base
from src.core.board.user import User
from src.core.board.sitiosHistoricos import SitiosHistoricos
import enum

class ActionType(enum.Enum):
    CREACION = "Creación"
    EDICION = "Edición"
    ELIMINACION = "Eliminación"
    CAMBIO_ESTADO = "Cambio de estado"
    CAMBIO_TAGS = "Cambio de tags"
    OTRA = "Otra"

class SiteModifications(Base):
    __tablename__ = "site_modifications"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    site_id: Mapped[int] = mapped_column(ForeignKey("sitiosHistoricos.id"), nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    action: Mapped[ActionType] = mapped_column(Enum(ActionType), nullable=False)
    date: Mapped[datetime] = mapped_column(default=datetime.utcnow, nullable=False)

    # Relaciones
    user: Mapped["User"] = relationship("User", backref="site_modifications")
    site: Mapped["SitiosHistoricos"] = relationship("SitiosHistoricos", backref="modifications")
