
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import DateTime, Enum, Table, Column, ForeignKey
from datetime import datetime
from geoalchemy2.types import Geography
from geoalchemy2.shape import to_shape
from ..database import Base, db
from typing import List


from .sitio_tag import sitio_tag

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
    borrado: Mapped[bool]= mapped_column(nullable=False, default=False)
    
    tags: Mapped[List["Tag"]] = relationship(
        "Tag",
        secondary=sitio_tag, 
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
    
    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "descripcionBreve": self.descripcionBreve,
            "descripcionCompleta": self.descripcionCompleta,
            "ciudad": self.ciudad,
            "provincia": self.provincia,
            "ubicacionGeo": str(self.ubicacionGeo) if self.ubicacionGeo else None,
            "estadoConservacion": self.estadoConservacion,
            "añoInaguracion": self.añoInaguracion,
            "categoria": self.categoria,
            "fechaDeRegistro": self.fechaDeRegistro.isoformat() if self.fechaDeRegistro else None,
            "isVisible": self.isVisible,
            "borrado": self.borrado
        }
    
    def masRecientes(limit: int = 5):
        return db.session.query(SitiosHistoricos).filter_by(borrado=False).order_by(SitiosHistoricos.fechaDeRegistro.desc()).limit(limit).all()
    

