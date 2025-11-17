from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import text


class Base(DeclarativeBase):
    pass

db = SQLAlchemy()


def init_app(app):
    db.init_app(app)
    return db


def reset_db():
    print("Resetting database...")
    
    # Importar todos los modelos para asegurar que estén registrados
    from .board import User, Role, Tag, SitiosHistoricos, Permission, Flag, Resena, EstadoResena,local_user,ouath_user
    from .board.siteModifications.siteModifications import SiteModifications
    
    # Eliminar tablas con CASCADE
    print("Usando DROP CASCADE para PostgreSQL...")
    with db.engine.begin() as connection:
        # Obtener todas las tablas del metadata
        table_names = Base.metadata.tables.keys()
        
        # Eliminar cada tabla con CASCADE
        for table_name in reversed(list(table_names)):
            try:
                connection.execute(text(f'DROP TABLE IF EXISTS "{table_name}" CASCADE'))
                print(f"  ✓ Tabla {table_name} eliminada")
            except Exception as e:
                print(f"  ✗ Error al eliminar {table_name}: {e}")
    
    # Crear todas las tablas
    print("\nCreando tablas...")
    Base.metadata.create_all(bind=db.engine)
    
    print("✓ Database reset completed.")
