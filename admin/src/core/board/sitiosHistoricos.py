
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import DateTime, Enum, Table, Column, ForeignKey
from datetime import datetime
from geoalchemy2.types import Geography
from geoalchemy2.shape import to_shape
from ..database import Base, db
from typing import List
from src.core.board.imagenes_sitio import imagenes_sitio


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
    portada_id: Mapped[int] = mapped_column(ForeignKey("imagenes_sitio.id"), nullable=True)
    
    tags: Mapped[List["Tag"]] = relationship(
        "Tag",
        secondary=sitio_tag, 
        back_populates="sitios"
    )

        # Relaciones con favoritos y reseñas
    favoritos: Mapped[List["Favorito"]] = relationship(
        "Favorito",
        back_populates="sitio",
        cascade="all, delete-orphan"
    )
    resenas: Mapped[List["Resena"]] = relationship(
        "Resena",
        back_populates="sitio",
        cascade="all, delete-orphan"
    )

    imagenes: Mapped[List["imagenes_sitio"]] = relationship(
        "imagenes_sitio",
        foreign_keys="[imagenes_sitio.sitio_id]",
        back_populates="sitio",
        cascade="all, delete-orphan"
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
            "borrado": self.borrado,
            "image": self.obtener_url_portada(),
            "images": [img.to_dict() for img in self.imagenes]
        }
    
    def get_images(self):
        """Devuelve todas las imágenes del sitio"""
        return self.imagenes

    def obtener_url_portada(self):
        """Devuelve la URL de la imagen de portada si existe"""
        if self.portada_id:
            imagen = db.session.get(imagenes_sitio, self.portada_id)
            if imagen:
                return imagen.url_imagen
        return None

    # Model convenience methods to avoid using db.session in controllers/blueprints
    @classmethod
    def get_all(cls):
        """Return all sitios (use with caution for large datasets)."""
        return db.session.query(cls).all()

    @classmethod
    def get_by_id(cls, sitio_id: int):
        """Return a sitio by its ID or None if not found."""
        return db.session.get(cls, sitio_id)
    
    @classmethod
    def create_from_dict(cls, data: dict):
        """Create a SitiosHistoricos instance from a dict and commit it.

        Expected keys: name, short_description/descripcionBreve, description/descripcionCompleta,
        city/ciudad, province/provincia, lat, long or ubicacionGeo, state_of_conservation/estadoConservacion,
        category/categoria, isVisible (optional).
        """
        # Map incoming keys to model fields (accept both english/spanish keys)
        name = data.get("name") or data.get("nombre")
        descripcionBreve = data.get("short_description") or data.get("descripcionBreve")
        descripcionCompleta = data.get("description") or data.get("descripcionCompleta")
        ciudad = data.get("city") or data.get("ciudad")
        provincia = data.get("province") or data.get("provincia")
        # ubicacion: either provided as WKT string in 'ubicacionGeo' or as lat/long
        ubicacionGeo = data.get("ubicacionGeo")
        if not ubicacionGeo and (data.get("lat") is not None and data.get("long") is not None):
            ubicacionGeo = f'POINT({data.get("long")} {data.get("lat")})'

        estadoConservacion = data.get("state_of_conservation") or data.get("estadoConservacion")
        categoria = data.get("category") or data.get("categoria") or "general"
        añoInaguracion = data.get("añoInaguracion") or data.get("anioInaguracion") or data.get("year") or 0
        isVisible = data.get("isVisible") if data.get("isVisible") is not None else True

        sitio = cls(
            name=name,
            descripcionBreve=descripcionBreve,
            descripcionCompleta=descripcionCompleta,
            ciudad=ciudad,
            provincia=provincia,
            ubicacionGeo=ubicacionGeo,
            estadoConservacion=estadoConservacion,
            categoria=categoria,
            añoInaguracion=añoInaguracion,
            isVisible=isVisible,
            borrado=False
        )
        db.session.add(sitio)
        db.session.commit()
        return sitio

    @classmethod
    def add_favorite(cls, sitio_id: int, user_id: int):
        """Add a favorite for a user to a sitio. Returns the Favorito instance or None if sitio not found."""
        from src.core.board.favorito import Favorito

        sitio = cls.get_by_id(sitio_id)
        if not sitio:
            return None

        existe = db.session.query(Favorito).filter_by(user_id=user_id, sitio_id=sitio.id).first()
        if not existe:
            fav = Favorito(user_id=user_id, sitio_id=sitio.id)
            db.session.add(fav)
            db.session.commit()
            return fav
        return existe

    @classmethod
    def remove_favorite(cls, sitio_id: int, user_id: int) -> bool:
        """Remove a user's favorite for a sitio. Returns True if removed, False otherwise."""
        from src.core.board.favorito import Favorito

        fav = db.session.query(Favorito).filter_by(user_id=user_id, sitio_id=sitio_id).first()
        if fav:
            db.session.delete(fav)
            db.session.commit()
            return True
        return False

    @classmethod
    def favorites_for_user(cls, user_id: int, pagina: int = 1, por_pagina: int = 25, orden: str = "fecha_creacion", direccion: str = "desc"):
        """Return (sitios, total, total_paginas) favorited by a user, paginated.

        orden puede ser 'fecha_creacion' (de favorito) o 'fechaDeRegistro' (del sitio).
        """
        from src.core.board.favorito import Favorito

        query = db.session.query(cls).join(Favorito, Favorito.sitio_id == cls.id).filter(Favorito.user_id == user_id)

        # ordenar por fecha del favorito si se solicita
        if orden == "fecha_creacion":
            orden_col = Favorito.fecha_creacion
        else:
            orden_col = cls.fechaDeRegistro

        if direccion == "desc":
            query = query.order_by(orden_col.desc())
        else:
            query = query.order_by(orden_col.asc())

        total = query.count()
        offset = (max(1, pagina) - 1) * por_pagina
        sitios = query.limit(por_pagina).offset(offset).all()
        total_paginas = (total + por_pagina - 1) // por_pagina
        return sitios, total, total_paginas
    
    @classmethod
    def masRecientes(cls, limit: int = 5):
        return db.session.query(cls).filter_by(borrado=False).order_by(cls.fechaDeRegistro.desc()).limit(limit).all()
    
    @classmethod
    def top_puntuados(cls, limit: int = 10):
        """
        Devuelve los sitios mejor calificados según el promedio de calificaciones de sus reseñas aprobadas.
        Retorna una lista de tuplas (sitio, promedio_calificacion, cantidad_resenas).
        """
        from sqlalchemy import func
        from src.core.board.resena import Resena, EstadoResena
        
        # Subconsulta para calcular promedio de calificaciones por sitio
        subquery = (
            db.session.query(
                Resena.sitio_id,
                func.avg(Resena.calificacion).label('promedio'),
                func.count(Resena.id).label('total_resenas')
            )
            .filter(Resena.estado == EstadoResena.APROBADA.value)
            .group_by(Resena.sitio_id)
            .subquery()
        )
        
        # Join con sitios y ordenar por promedio descendente
        resultados = (
            db.session.query(
                cls,
                subquery.c.promedio,
                subquery.c.total_resenas
            )
            .join(subquery, cls.id == subquery.c.sitio_id)
            .filter(cls.borrado == False)
            .order_by(subquery.c.promedio.desc())
            .limit(limit)
            .all()
        )
        
        return resultados


