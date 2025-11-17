from sqlalchemy import ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from ..database import Base, db
from datetime import datetime
from sqlalchemy import String

class imagenes_sitio(Base):
    __tablename__ = "imagenes_sitio"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    sitio_id: Mapped[int] = mapped_column(ForeignKey("sitiosHistoricos.id"), nullable=False)
    titulo: Mapped[str] = mapped_column(String(100), nullable=False)
    url_imagen: Mapped[str] = mapped_column(nullable=False)
    descripcion: Mapped[str] = mapped_column(nullable=True)
    fecha_subida: Mapped[DateTime] = mapped_column(DateTime, default=datetime.now(), nullable=False)

    sitio: Mapped["SitiosHistoricos"] = relationship(
        "SitiosHistoricos",
        foreign_keys=[sitio_id],
        back_populates="imagenes"
    )


    def to_dict(self):
        return {
            "id": self.id,
            "sitio_id": self.sitio_id,
            "titulo": self.titulo,
            "url_imagen": self.url_imagen,
            "descripcion": self.descripcion,
            "fecha_subida": self.fecha_subida.isoformat() if self.fecha_subida else None
        }

   