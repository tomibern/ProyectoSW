from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass

db = SQLAlchemy()


def init_app(app):
    db.init_app(app)
    return db


def reset_db():
    print("Resetting database...")
    
    # Importar todos los modelos para asegurar que estén registrados
    from .board import User, Role, Tag, SitiosHistoricos, Permission, Flag
    
    # Eliminar todas las tablas
    Base.metadata.drop_all(bind=db.engine)
    
    # Crear todas las tablas
    Base.metadata.create_all(bind=db.engine)
    
    print("Database reset completed.")
