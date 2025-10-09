from src.core.database import db
from .user import User
from .user import UserRegistration
from .role import RoleEnum, Role

from .tag import Tag
from .sitiosHistoricos import SitiosHistoricos

def list_users():
    users = db.session.query(User).all()
    return users

def create_user(user_data:UserRegistration, role:RoleEnum):
    return User.from_registration(user_data, role)

def create_default_roles():
    for role_name in RoleEnum:
        if not db.session.query(Role).filter_by(name=role_name.value).first():
            role = Role(name=role_name.value)
            db.session.add(role)
    db.session.commit()