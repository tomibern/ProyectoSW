from flask import Blueprint, render_template, request, redirect, url_for, flash

bp = Blueprint('sitios-historicos', __name__, url_prefix='/sitiosHistoricos')

REGISTER_TEMPLATE = 'sitiosHistoricos/register.html'
EDIT_TEMPLATE = 'sitiosHistoricos/edit.html'
LIST_ROUTE = 'sitiosHistoricos'
# USER_NOT_FOUND_MSG = 'Usuario no encontrado'

@bp.route('/')
def listar_sitios():
    return render_template('sitios-historicos/sitios-historicos-inicio.html')