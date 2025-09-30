from src.core.database import db
from .user.user import User


def list_users():
    users = db.session.query(User).all()
    return users

def create_user(**kwargs):
    user = User(**kwargs)
    db.session.add(user)
    db.session.commit()
    return user