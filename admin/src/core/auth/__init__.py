from ..board.user import User
from flask import session
def check_user(user:User,password: str) -> bool:
    return user.check_password(password)

def get_user_by_email(email: str) -> User | None:
    return User.find_by_email(email)

def create_session(user: User):
    session["user_id"] = user.id
    session["user_email"] = user.email
    session["user_role"] = user.role.name
    session["system_admin"] = user.system_admin

def clear_session() -> bool:
    if session.get("user_id"):
        session.clear()
        return True
    return False