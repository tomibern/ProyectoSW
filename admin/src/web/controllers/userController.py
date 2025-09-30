from flask import Blueprint, render_template
from src.core.user.user import User

bp=Blueprint('user', __name__, url_prefix='/user')

@bp.route('/userlist')
def user():
    pass