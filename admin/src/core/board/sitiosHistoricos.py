from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import DateTime, Enum
from datetime import datetime
from ..database import Base, db

import enum

class EstadoConservacion(enum.Enum):
    BUENO = "Bueno"
    REGULAR = "Regular"
    MALO = "Malo"

class SitiosHistoricos(Base):
    __tablename__ = "sitiosHistoricos"
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(nullable=False)
    descripcionBreve: Mapped[str] = mapped_column(nullable=False)
    descripcionCompleta: Mapped[str] = mapped_column(nullable=False)
    ciudad: Mapped[str] = mapped_column(nullable=False)
    provincia: Mapped[str] = mapped_column(nullable=False)
    ubicacionGeo: Mapped[str] = mapped_column(nullable=False)
    estadoConservacion: Mapped[str]= mapped_column(Enum(EstadoConservacion, name="estado_conservacion_enum"), nullable=False)
    añoInaguracion: Mapped[int]= mapped_column(nullable=False)
    categoria : Mapped[str]= mapped_column(nullable=False)
    fechaDeRegistro: Mapped[datetime]= mapped_column(DateTime, default=datetime.utcnow(), nullable=False)
    isVisible: Mapped[bool]= mapped_column(nullable=False)

