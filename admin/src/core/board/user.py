from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, DateTime, String, Table
from ..database import Base, db
from .role import Role
from typing import Self, Optional
from .role import RoleEnum
from datetime import datetime
from ..utils import hash_password, verify_password
from .sitiosHistoricos import SitiosHistoricos

class UserRegistration():
    email: str
    name: str
    lastaname: str
    password: str

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(nullable=False)
    lastname: Mapped[str] = mapped_column(nullable=False)
    email: Mapped[str] = mapped_column(unique=True, nullable=False)
    active: Mapped[bool] = mapped_column(default=True, nullable=False)
    system_admin: Mapped[bool] = mapped_column(default=False, nullable=False)
    fecha_creacion: Mapped[datetime] = mapped_column(DateTime, default=datetime.now(), nullable=False)
    role_id: Mapped[int] = mapped_column(ForeignKey("roles.id"), nullable=False)
    role: Mapped[Role] = relationship(Role)
    block :Mapped[bool] = mapped_column(default=False, nullable=False)
    avatar: Mapped[str] = mapped_column(String(255), nullable=True)
    
    # Relaciones
    oauth_user: Mapped[Optional["OauthUser"]] = relationship(
        "OauthUser",
        foreign_keys="OauthUser.id",
        back_populates="usuario",
        uselist=False
    )
    resenas_moderadas: Mapped[list["Resena"]] = relationship(
        "Resena",
        foreign_keys="Resena.moderador_id",
        back_populates="moderador"
    )
    


    def __repr__(self):
        role_name = self.role.name if self.role else None
        return f"<User(id={self.id}, name='{self.name}', email='{self.email}', role={role_name})>"


    def save(self) -> Self:
        db.session.add(self)
        db.session.commit()
        return self
    
    def to_dict(self):
        return {
        "id": self.id,
        "name": self.name,
        "email": self.email,
        #Se necesitan los to_dict para que funcione en json
    }

    @classmethod
    def from_registration(cls,user_data:UserRegistration,role:RoleEnum) -> Self:
        """
        Crea un usuario base desde datos de registro.
        Luego usar LocalAuth.create() para agregar autenticación local.
        """
        role_id = Role.find_by_name(role).id
        cls.check_not_exists_mail(user_data.email)

        user = cls(
            email=user_data.email,
            name=user_data.name,
            lastname=user_data.lastaname,
            role_id=role_id,
            active=True,
            system_admin=False
        )
        return user.save()
    @classmethod
    def from_oauth(cls, user_data) -> Self:
        """
        Crea un usuario desde datos OAuth o retorna el usuario existente.
        No lanza excepción si el email ya existe, retorna el usuario existente.
        """
        email = user_data['email']
        
        # Verificar si el usuario ya existe
        existing_user = cls.find_by_email(email)
        if existing_user:
            # Usuario ya existe, retornarlo
            return existing_user
        
        # Usuario no existe, crear uno nuevo
        role_id = Role.find_by_name(RoleEnum.PUBLIC_USER).id
        user = cls(
            email=email,
            name=user_data.get('given_name', ''),
            avatar=user_data.get('picture', ''),
            lastname=user_data.get('family_name', ''),
            role_id=role_id,
            active=True,
            system_admin=False
        )
        
        return user.save()
    def has_local_auth(self) -> bool:
        """Verifica si el usuario tiene autenticación local (contraseña)"""
        from .local_user import LocalAuth
        return LocalAuth.exists_for_user(self.id)
    
    def has_oauth_auth(self, provider: str = None) -> bool:
        """Verifica si el usuario tiene autenticación OAuth"""
        from .ouath_user import OAuthAuth
        if provider:
            return OAuthAuth.exists_for_user(self.id, provider)
        return OAuthAuth.exists_for_user(self.id)
    
    @classmethod
    def find_by_active(cls,active:bool) -> list[Self]:
        return db.session.query(cls).filter_by(active=active).all()

    @classmethod
    def find_by_email(cls,email:str) -> Optional[Self]:
        return db.session.query(cls).filter_by(email=email).first()

    @classmethod
    def find_by_role_name(cls,role:RoleEnum) -> list[Self]:
        return db.session.query(cls).join(Role).filter(Role.name == role.value).all()

    @classmethod
    def exists_by_email(cls,email:str) -> bool:
        if(cls.find_by_email(email=email)):
            return True
        else:
            return False
        
    @classmethod 
    def check_not_exists_mail(cls,email:str):
        if(cls.exists_by_email(email)):
            raise ValueError(f"El email {email} ya esta registrado")
        
    @classmethod
    def get_all(cls) -> list[Self]:
        return db.session.query(cls).all()

    @classmethod
    def find_by_id(cls, user_id: int) -> Optional[Self]:
        """
        Busca un usuario por su ID.
        
        Args:
            user_id (int): El ID del usuario a buscar
            
        Returns:
            Optional[User]: El usuario encontrado o None si no existe
        """
        return db.session.query(cls).filter_by(id=user_id).first()

    def update(self, **kwargs) -> Self:
        """
        Actualiza los campos del usuario.
        
        Args:
            **kwargs: Campos a actualizar
            
        Returns:
            Self: La instancia del usuario actualizado
        """
        for key, value in kwargs.items():
            if hasattr(self, key):
                # Si es contraseña, hashearla
                if key == 'password' and value:
                    setattr(self, 'password_hash', hash_password(value))
                elif key != 'password':  # No actualizar campo 'password' directamente
                    setattr(self, key, value)
        
        db.session.commit()
        return self

    @classmethod
    def delete_by_id(cls, user_id: int) -> bool:
        """
        Elimina un usuario por su ID.
        
        Args:
            user_id (int): El ID del usuario a eliminar
            
        Returns:
            bool: True si se eliminó correctamente, False si no existe
        """
        user = cls.find_by_id(user_id)
        if user:
            db.session.delete(user)
            db.session.commit()
            return True
        return False

    @classmethod
    def delete_by_email(cls,email:str) -> bool:
        user = cls.find_by_email(email)
        if user:
            db.session.delete(user)
            db.session.commit()
            return True
        return False
    
    @classmethod
    def has_permission(cls, user_id: int, permission_name: str) -> bool:
        """
        Verifica si un usuario tiene un permiso específico a través de su rol.
        """
        user = cls.find_by_id(user_id)
        if not user or user.block:
            return False
        # Si el usuario es admin, tiene todos los permisos
        if user.role and user.role.name == RoleEnum.ADMIN:
            return True
        # Verifica el permiso por el rol
        if user.role:
            return user.role.has_permission(permission_name)
        return False
    
    
    """"    Indica si el usuario es administrador del sistema."""
    def is_system_admin(self) -> bool:
        return self.system_admin
    
    def is_favorite(self, sitio_id: int) -> bool:
        """Verifica si el sitio es favorito del usuario."""
        from .favorito import Favorito
        return db.session.query(Favorito).filter_by(
            user_id=self.id,
            sitio_id=sitio_id
        ).first() is not None
