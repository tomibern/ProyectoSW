from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, DateTime, Table, Column, ForeignKey
from sqlalchemy.exc import IntegrityError
from ..database import Base, db
from typing import Self, Optional, List
from datetime import datetime
import re

# Import only the association table for use in secondary, not the model class
from .sitiosHistoricos import sitio_tag_association


# Tabla de asociación para la relación many-to-many entre sitios y tags
sitio_tag_association = Table(
    'sitio_tag',
    Base.metadata,
    Column('sitio_id', ForeignKey('sitiosHistoricos.id'), primary_key=True),
    Column('tag_id', ForeignKey('tags.id'), primary_key=True)
)

class Tag(Base):
    __tablename__ = "tags"
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    nombre: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    slug: Mapped[str] = mapped_column(String(60), unique=True, nullable=False)
    fecha_creacion: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, nullable=False)
    
    # Relación many-to-many con sitios históricos
    from typing import Any
    sitios: Mapped[Any] = relationship(
        "SitiosHistoricos", 
        secondary=sitio_tag_association, 
        back_populates="tags"
    )
    
    def __init__(self, nombre: str):
        self.nombre = self._normalize_nombre(nombre)
        self.slug = self._generate_slug(self.nombre)
    
    def __repr__(self):
        return f"<Tag(id={self.id}, nombre='{self.nombre}', slug='{self.slug}')>"
    
    @staticmethod
    def _normalize_nombre(nombre: str) -> str:
        """
        Normaliza el nombre del tag (capitaliza primera letra de cada palabra).
        """
        return nombre.strip().title()
    
    @staticmethod
    def _generate_slug(nombre: str) -> str:
        """
        Genera un slug único a partir del nombre.
        Convierte a minúsculas, reemplaza espacios y caracteres especiales por guiones.
        """
        # Convertir a minúsculas y reemplazar espacios por guiones
        slug = nombre.lower()
        # Reemplazar caracteres especiales por guiones
        slug = re.sub(r'[^a-z0-9\s-]', '', slug)
        # Reemplazar espacios y múltiples guiones por un solo guión
        slug = re.sub(r'[\s-]+', '-', slug)
        # Remover guiones al inicio y final
        slug = slug.strip('-')
        return slug
    
    def save(self) -> Self:
        """
        Guarda el tag en la base de datos.
        """
        try:
            db.session.add(self)
            db.session.commit()
            return self
        except IntegrityError:
            db.session.rollback()
            raise ValueError(f"El tag '{self.nombre}' ya existe")
    
    def update(self, nombre: str) -> Self:
        """
        Actualiza el tag.
        """
        try:
            self.nombre = self._normalize_nombre(nombre)
            self.slug = self._generate_slug(self.nombre)
            db.session.commit()
            return self
        except IntegrityError:
            db.session.rollback()
            raise ValueError(f"El tag '{nombre}' ya existe")
    
    def delete(self) -> bool:
        """
        Elimina el tag si no está asignado a ningún sitio.
        """
        if self.sitios:
            raise ValueError(f"No se puede eliminar el tag '{self.nombre}' porque está asignado a {len(self.sitios)} sitio(s)")
        
        try:
            db.session.delete(self)
            db.session.commit()
            return True
        except Exception as e:
            db.session.rollback()
            raise ValueError(f"Error al eliminar el tag: {str(e)}")
    
    @classmethod
    def create(cls, nombre: str) -> Self:
        """
        Crea un nuevo tag validando la longitud del nombre.
        """
        nombre = nombre.strip()
        
        # Validar longitud
        if len(nombre) < 3 or len(nombre) > 50:
            raise ValueError("El nombre del tag debe tener entre 3 y 50 caracteres")
        
        # Verificar si ya existe (case-insensitive)
        if cls.find_by_nombre_insensitive(nombre):
            raise ValueError(f"El tag '{nombre}' ya existe")
        
        tag = cls(nombre)
        return tag.save()
    
    @classmethod
    def find_by_id(cls, tag_id: int) -> Optional[Self]:
        """
        Busca un tag por su ID.
        """
        return db.session.query(cls).filter_by(id=tag_id).first()
    
    @classmethod
    def find_by_nombre(cls, nombre: str) -> Optional[Self]:
        """
        Busca un tag por su nombre exacto.
        """
        return db.session.query(cls).filter_by(nombre=nombre).first()
    
    @classmethod
    def find_by_nombre_insensitive(cls, nombre: str) -> Optional[Self]:
        """
        Busca un tag por su nombre (case-insensitive).
        """
        return db.session.query(cls).filter(cls.nombre.ilike(nombre)).first()
    
    @classmethod
    def find_by_slug(cls, slug: str) -> Optional[Self]:
        """
        Busca un tag por su slug.
        """
        return db.session.query(cls).filter_by(slug=slug).first()
    
    @classmethod
    def search_by_nombre(cls, termino: str) -> List[Self]:
        """
        Busca tags que contengan el término en su nombre.
        """
        return db.session.query(cls).filter(
            cls.nombre.ilike(f"%{termino}%")
        ).all()
    
    @classmethod
    def get_all_paginated(cls, page: int = 1, per_page: int = 25, order_by: str = 'nombre', order_direction: str = 'asc') -> dict:
        """
        Obtiene todos los tags con paginación y ordenamiento.
        
        Args:
            page: Número de página (desde 1)
            per_page: Elementos por página (máximo 25)
            order_by: Campo por el cual ordenar ('nombre' o 'fecha_creacion')
            order_direction: Dirección del ordenamiento ('asc' o 'desc')
        
        Returns:
            dict: Diccionario con tags, información de paginación y metadatos
        """
        # Validar parámetros
        per_page = min(per_page, 25)  # Máximo 25 por página
        
        # Construir query base
        query = db.session.query(cls)
        
        # Aplicar ordenamiento
        if order_by == 'fecha_creacion':
            if order_direction == 'desc':
                query = query.order_by(cls.fecha_creacion.desc())
            else:
                query = query.order_by(cls.fecha_creacion.asc())
        else:  # Por defecto ordenar por nombre
            if order_direction == 'desc':
                query = query.order_by(cls.nombre.desc())
            else:
                query = query.order_by(cls.nombre.asc())
        
        # Aplicar paginación manualmente
        total = query.count()
        items = query.offset((page - 1) * per_page).limit(per_page).all()
        
        # Calcular metadatos de paginación
        pages = (total + per_page - 1) // per_page  # Redondeo hacia arriba
        has_prev = page > 1
        has_next = page < pages
        prev_num = page - 1 if has_prev else None
        next_num = page + 1 if has_next else None
        
        return {
            'tags': items,
            'total': total,
            'pages': pages,
            'current_page': page,
            'per_page': per_page,
            'has_prev': has_prev,
            'has_next': has_next,
            'prev_num': prev_num,
            'next_num': next_num
        }
    
    @classmethod
    def get_all(cls) -> List[Self]:
        """
        Obtiene todos los tags ordenados por nombre.
        """
        return db.session.query(cls).order_by(cls.nombre.asc()).all()
    
    @classmethod
    def get_count(cls) -> int:
        """
        Obtiene el total de tags.
        """
        return db.session.query(cls).count()
    
    @classmethod
    def delete_by_id(cls, tag_id: int) -> bool:
        """
        Elimina un tag por su ID.
        """
        tag = cls.find_by_id(tag_id)
        if not tag:
            raise ValueError("Tag no encontrado")
        
        return tag.delete()
