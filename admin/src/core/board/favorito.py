# src/core/board/favorito.py
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, DateTime
from datetime import datetime
from ..database import Base
from .sitiosHistoricos import SitiosHistoricos

class Favorito(Base):
    __tablename__ = "favoritos"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    sitio_id: Mapped[int] = mapped_column(ForeignKey("sitiosHistoricos.id"), nullable=False)
    fecha_creacion: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, nullable=False)

    # Relaciones
    usuario: Mapped["OauthUser"] = relationship(
        "OauthUser",
        foreign_keys=[user_id],
        primaryjoin="Favorito.user_id==OauthUser.id",
        back_populates="favoritos"
    )
    sitio: Mapped["SitiosHistoricos"] = relationship("SitiosHistoricos", back_populates="favoritos")

