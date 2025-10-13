
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import DateTime, Enum, Table, Column, ForeignKey
from datetime import datetime
from geoalchemy2.types import Geography
from geoalchemy2.shape import to_shape
from ..database import Base, db
from typing import List

# Import the association table from a dedicated module to avoid circular imports
from .association_tables import sitio_tag_association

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
    estadoConservacion: Mapped[str]= mapped_column(Enum(EstadoConservacion, name="estado_conservacion_enum"), nullable=False)
    añoInaguracion: Mapped[int]= mapped_column(nullable=False)
    categoria : Mapped[str]= mapped_column(nullable=False)
    fechaDeRegistro: Mapped[datetime]= mapped_column(DateTime, default=datetime.now, nullable=False)
    isVisible: Mapped[bool]= mapped_column(nullable=False)
    
    # Relación many-to-many con tags
    from .tag import sitio_tag_association
    from typing import Any
    tags: Mapped[Any] = relationship(
        "Tag", 
        secondary=sitio_tag_association, 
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
    
    # def to_dict(self) -> dict:
    # return {
    #     "id": self.id,
    #     "email": self.email,
    #     "title": self.title,
    #     "description": self.description,
    #     "status": self.status,
    #     "reason": self.reason,
    #     "inserted_at": self.inserted_at.isoformat() if self.inserted_at else None,
    #     "updated_at": self.updated_at.isoformat() if self.updated_at else None
    # }
    
    # def to_dict(self) -> dict:
    # return {
    #     "id": self.id,
    #     "email": self.email,
    #     "title": self.title,
    #     "description": self.description,
    #     "status": self.status,
    #     "reason": self.reason,
    #     "inserted_at": self.inserted_at.isoformat() if self.inserted_at else None,
    #     "updated_at": self.updated_at.isoformat() if self.updated_at else None
    # }

