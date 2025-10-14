from datetime import datetime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Enum, ForeignKey
from src.core.database import Base
from src.core.board.user import User
from src.core.board.sitiosHistoricos import SitiosHistoricos
import enum
import pytz

ARG_TIMEZONE = pytz.timezone("America/Argentina/Buenos_Aires")

def now_argentina():
    return datetime.now(ARG_TIMEZONE)

# Tipos de acciones que se pueden registrar sobre un sitio histórico
class ActionType(enum.Enum):
    CREACION = "CREACION"
    EDICION = "EDICION" 
    ELIMINACION = "ELIMINACION"
    CAMBIO_ESTADO = "CAMBIO_ESTADO"
    CAMBIO_TAGS = "CAMBIO_TAGS"
    OTRA = "OTRA"

class SiteModifications(Base):
    __tablename__ = "site_modifications"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    site_id: Mapped[int] = mapped_column(ForeignKey("sitiosHistoricos.id"), nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    # Tipo de acción que se realizó sobre el sitio - guardamos el valor como string
    action: Mapped[str] = mapped_column(nullable=False)
    # Fecha y hora en que se realizó la modificación
    date: Mapped[datetime] = mapped_column(default=now_argentina, nullable=False)


    # Usuario que realizó la acción
    user: Mapped["User"] = relationship("User", backref="site_modifications")
    # Sitio histórico afectado
    site: Mapped["SitiosHistoricos"] = relationship("SitiosHistoricos", backref="modifications")
