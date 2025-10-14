
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import DateTime, Enum, Table, Column, ForeignKey
from datetime import datetime
from geoalchemy2.types import Geography
from geoalchemy2.shape import to_shape
from ..database import Base, db
from typing import List

# Import the association table from a dedicated module to avoid circular imports
from .tag_sitio import tag_sitio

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
    # ubicacionGeo: Mapped[str] = mapped_column(nullable=False)
    ubicacionGeo: Mapped[str] = mapped_column(Geography(geometry_type="POINT", srid=4326), nullable=False)
    estadoConservacion: Mapped[str]= mapped_column(nullable=False)
    añoInaguracion: Mapped[int]= mapped_column(nullable=False)
    categoria : Mapped[str]= mapped_column(nullable=False)
    fechaDeRegistro: Mapped[datetime]= mapped_column(DateTime, default=datetime.now, nullable=False)
    isVisible: Mapped[bool]= mapped_column(nullable=False)
    
    tags: Mapped[List["Tag"]] = relationship(
        "Tag",
        secondary=tag_sitio, 
        back_populates="sitios"
    )

    @property
    def lat(self) -> float:
        """Devuelve la latitud del punto"""
        if self.location:
            punto = to_shape(self.location)
            return punto.y  # latitud
        return None

    @property
    def lon(self) -> float:
        """Devuelve la longitud del punto"""
        if self.location:
            punto = to_shape(self.location)
            return punto.x  # longitud
        return None
    

