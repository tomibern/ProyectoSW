from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, DateTime, Integer, Text, ForeignKey, Enum
from datetime import datetime
from ..database import Base, db
from typing import Optional
from src.core.board.user import User
import enum

class EstadoResena(enum.Enum):
    PENDIENTE = "PENDIENTE"
    APROBADA = "APROBADA"
    RECHAZADA = "RECHAZADA"

class Resena(Base):
    __tablename__ = "resenas"
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    sitio_id: Mapped[int] = mapped_column(ForeignKey("sitiosHistoricos.id"), nullable=False)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    calificacion: Mapped[int] = mapped_column(Integer, nullable=False)  # 1-5
    contenido: Mapped[str] = mapped_column(Text, nullable=False)
    estado: Mapped[str] = mapped_column(String(20), default=EstadoResena.PENDIENTE.value, nullable=False)
    motivo_rechazo: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    fecha_creacion: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, nullable=False)
    fecha_moderacion: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    moderador_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"), nullable=True)
    
    # Relaciones
    sitio: Mapped["SitiosHistoricos"] = relationship("SitiosHistoricos", back_populates="resenas")
    usuario: Mapped["OauthUser"] = relationship(
        "OauthUser",
        foreign_keys=[usuario_id],
        primaryjoin="Resena.usuario_id==OauthUser.id",
        back_populates="resenas"
    )
    moderador: Mapped[Optional["User"]] = relationship(
        "User",
        foreign_keys=[moderador_id],
        back_populates="resenas_moderadas"
    )

    def __repr__(self):
        return f"<Resena(id={self.id}, sitio_id={self.sitio_id}, calificacion={self.calificacion}, estado='{self.estado}')>"
    
    @property
    def sitio_name(self) -> str:
        return self.sitio.name if self.sitio else None

    @property
    def usuario_email(self) -> str:
        """Retorna el email del usuario que creó la reseña"""
        return self.usuario.email if self.usuario else ""
    
    @property
    def usuario_alias(self) -> str:
        """Retorna el nombre del usuario que creó la reseña"""
        if self.usuario:
            nombre_completo = f"{self.usuario.name} {self.usuario.lastname}".strip()
            return nombre_completo if nombre_completo else self.usuario.email
        return ""
    
    @staticmethod
    def delete_by_id(resena_id: int, user_id: int) -> bool:
        """Elimina una reseña solo si pertenece al usuario"""
        resena = db.session.query(Resena).filter_by(id=resena_id, usuario_id=user_id).first()
        if resena:
            db.session.delete(resena)
            db.session.commit()
            return True
        return False


    @staticmethod
    def get_all():
        """Obtiene todas las reseñas"""
        return db.session.query(Resena).all()
    
    @staticmethod
    def get_by_id(resena_id: int):
        """Obtiene una reseña por ID"""
        return db.session.get(Resena, resena_id)
    
    @staticmethod
    def verificar_resena_existente(sitio_id: int, usuario_id: int):
        """Verifica si un usuario ya tiene una reseña en un sitio específico"""
        return db.session.query(Resena).filter_by(
            sitio_id=sitio_id,
            usuario_id=usuario_id
        ).first()
    
    @staticmethod
    def crear(datos: dict):
        """Crea una nueva reseña"""
        resena = Resena(**datos)
        db.session.add(resena)
        db.session.commit()
        return resena
    
    @staticmethod
    def aprobar(resena_id: int, moderador_id: int):
        """Aprueba una reseña"""
        resena = Resena.get_by_id(resena_id)
        if not resena:
            raise ValueError("Reseña no encontrada")
        
        resena.estado = EstadoResena.APROBADA.value
        resena.fecha_moderacion = datetime.now()
        resena.moderador_id = moderador_id
        resena.motivo_rechazo = None
        db.session.commit()
        return resena
    
    @staticmethod
    def rechazar(resena_id: int, moderador_id: int, motivo: str):
        """Rechaza una reseña con un motivo"""
        if not motivo or len(motivo.strip()) == 0:
            raise ValueError("El motivo de rechazo es obligatorio")
        if len(motivo) > 200:
            raise ValueError("El motivo de rechazo no puede exceder 200 caracteres")
        
        resena = Resena.get_by_id(resena_id)
        if not resena:
            raise ValueError("Reseña no encontrada")
        
        resena.estado = EstadoResena.RECHAZADA.value
        resena.fecha_moderacion = datetime.now()
        resena.moderador_id = moderador_id
        resena.motivo_rechazo = motivo.strip()
        db.session.commit()
        return resena
    
    @staticmethod
    def eliminar(resena_id: int):
        """Elimina una reseña permanentemente"""
        resena = Resena.get_by_id(resena_id)
        if not resena:
            raise ValueError("Reseña no encontrada")
        
        db.session.delete(resena)
        db.session.commit()
        return True
    
    @staticmethod
    def buscar_con_filtros(filtros: dict, orden: str = "fecha_creacion", direccion: str = "desc", pagina: int = 1, por_pagina: int = 25):
        """
        Busca reseñas con filtros opcionales
        
        Filtros disponibles:
        - estado: PENDIENTE, APROBADA, RECHAZADA
        - sitio_id: ID del sitio
        - usuario_id: ID del usuario
        - usuario_email: Email del usuario (búsqueda parcial)
        - calificacion_min: calificación mínima (1-5)
        - calificacion_max: calificación máxima (1-5)
        - fecha_desde: fecha desde (datetime)
        - fecha_hasta: fecha hasta (datetime)
        """
        from src.core.board.ouath_user import OauthUser
        
        query = db.session.query(Resena)
        
        # Aplicar filtros
        if filtros.get('estado'):
            query = query.filter(Resena.estado == filtros['estado'])
        
        if filtros.get('sitio_id'):
            query = query.filter(Resena.sitio_id == filtros['sitio_id'])
        
        if filtros.get('usuario_id'):
            query = query.filter(Resena.usuario_id == filtros['usuario_id'])
        
        if filtros.get('usuario_email'):
            # Join con OauthUser para filtrar por email
            query = query.join(OauthUser, Resena.usuario_id == OauthUser.id)
            query = query.filter(OauthUser.email.ilike(f"%{filtros['usuario_email']}%"))
        
        if filtros.get('calificacion_min'):
            query = query.filter(Resena.calificacion >= int(filtros['calificacion_min']))
        
        if filtros.get('calificacion_max'):
            query = query.filter(Resena.calificacion <= int(filtros['calificacion_max']))
        
        if filtros.get('fecha_desde'):
            query = query.filter(Resena.fecha_creacion >= filtros['fecha_desde'])
        
        if filtros.get('fecha_hasta'):
            # Incluir todo el día de fecha_hasta
            from datetime import timedelta
            fecha_hasta_fin = filtros['fecha_hasta'] + timedelta(days=1)
            query = query.filter(Resena.fecha_creacion < fecha_hasta_fin)
        
        # Aplicar ordenamiento
        if orden == 'fecha_creacion':
            orden_col = Resena.fecha_creacion
        elif orden == 'calificacion':
            orden_col = Resena.calificacion
        else:
            orden_col = Resena.fecha_creacion
        
        if direccion == 'desc':
            query = query.order_by(orden_col.desc())
        else:
            query = query.order_by(orden_col.asc())
        
        # Contar total
        total = query.count()
        
        # Aplicar paginación
        offset = (pagina - 1) * por_pagina
        resenas = query.limit(por_pagina).offset(offset).all()
        
        total_paginas = (total + por_pagina - 1) // por_pagina
        
        return resenas, total, total_paginas
