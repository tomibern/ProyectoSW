from src.core.database import db
from .user import User
from .user import UserRegistration
from .role import RoleEnum, Role
from .permissions import Permission, PermissionEnum
from.flags.flags import Flag, FlagEnum, DEFAULT_MESSAGES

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

def create_default_flags():
    for flag_name in FlagEnum:
        if not db.session.query(Flag).filter_by(name=flag_name.value).first():
            message = DEFAULT_MESSAGES.get(flag_name, None)
            flag = Flag(name=flag_name.value, message=message)
            db.session.add(flag)
    db.session.commit()