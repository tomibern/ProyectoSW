from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from src.core.board.resena import Resena, EstadoResena
from src.core.board.sitiosHistoricos import SitiosHistoricos
from src.core.board.permissions import PermissionEnum
from src.core.database import db
from src.web.handlers.auth import login_required, check
from datetime import datetime

bp = Blueprint('resenas', __name__, url_prefix='/resenas')

# Constantes
RESENAS_POR_PAGINA = 25
ROUTE_LISTAR = 'resenas.listar_resenas'
ROUTE_DETALLE = 'resenas.detalle_resena'

@bp.route('/', methods=['GET'])
@login_required
@check(PermissionEnum.REVIEW_READ)
def listar_resenas():
    """
    Lista todas las reseñas con filtros y paginación
    """
    try:
        # Obtener parámetros de búsqueda
        filtros = {}
        
        if request.args.get('estado'):
            filtros['estado'] = request.args.get('estado')
        
        if request.args.get('sitio_id'):
            filtros['sitio_id'] = int(request.args.get('sitio_id'))
        
        if request.args.get('calificacion_min'):
            filtros['calificacion_min'] = int(request.args.get('calificacion_min'))
        
        if request.args.get('calificacion_max'):
            filtros['calificacion_max'] = int(request.args.get('calificacion_max'))
        
        if request.args.get('fecha_desde'):
            try:
                filtros['fecha_desde'] = datetime.strptime(request.args.get('fecha_desde'), '%Y-%m-%d')
            except ValueError:
                pass
        
        if request.args.get('fecha_hasta'):
            try:
                filtros['fecha_hasta'] = datetime.strptime(request.args.get('fecha_hasta'), '%Y-%m-%d')
            except ValueError:
                pass
        
        if request.args.get('usuario_email'):
            filtros['usuario_email'] = request.args.get('usuario_email').strip()
        
        # Parámetros de ordenamiento y paginación
        orden = request.args.get('orden', 'fecha_creacion')
        direccion = request.args.get('direccion', 'desc')
        pagina = request.args.get('page', 1, type=int)
        
        # Validar orden
        if orden not in ['fecha_creacion', 'calificacion']:
            orden = 'fecha_creacion'
        if direccion not in ['asc', 'desc']:
            direccion = 'desc'
        
        # Buscar reseñas
        resenas, total, total_paginas = Resena.buscar_con_filtros(
            filtros=filtros,
            orden=orden,
            direccion=direccion,
            pagina=pagina,
            por_pagina=RESENAS_POR_PAGINA
        )
        
        # Obtener todos los sitios para el filtro
        sitios = db.session.query(SitiosHistoricos).order_by(SitiosHistoricos.name).all()
        
        return render_template(
            'resenas/list.html',
            resenas=resenas,
            sitios=sitios,
            total=total,
            pagina=pagina,
            total_paginas=total_paginas,
            filtros=filtros,
            orden=orden,
            direccion=direccion,
            EstadoResena=EstadoResena
        )
    
    except Exception as e:
        db.session.rollback()  # Rollback en caso de error
        flash(f'Error al cargar reseñas: {str(e)}', 'error')
        return render_template('resenas/list.html', resenas=[], sitios=[], total=0, pagina=1, total_paginas=0, 
                             filtros={}, orden='fecha_creacion', direccion='desc', EstadoResena=EstadoResena)


@bp.route('/<int:resena_id>', methods=['GET'])
@login_required
@check(PermissionEnum.REVIEW_READ)
def detalle_resena(resena_id):
    """
    Muestra el detalle de una reseña
    """
    try:
        resena = Resena.get_by_id(resena_id)
        if not resena:
            flash('Reseña no encontrada', 'error')
            return redirect(url_for(ROUTE_LISTAR))
        
        return render_template('resenas/detail.html', resena=resena, EstadoResena=EstadoResena)
    
    except Exception as e:
        flash(f'Error al cargar detalle: {str(e)}', 'error')
        return redirect(url_for(ROUTE_LISTAR))


@bp.route('/<int:resena_id>/aprobar', methods=['POST'])
@login_required
@check(PermissionEnum.REVIEW_UPDATE)
def aprobar_resena(resena_id):
    """
    Aprueba una reseña
    """
    try:
        moderador_id = session.get('user_id')
        if not moderador_id:
            flash('Error: usuario no autenticado', 'error')
            return redirect(url_for(ROUTE_LISTAR))
        
        Resena.aprobar(resena_id, moderador_id)
        flash('Reseña aprobada exitosamente', 'success')
        
    except ValueError as e:
        flash(str(e), 'error')
    except Exception as e:
        flash(f'Error al aprobar reseña: {str(e)}', 'error')
    
    # Redirigir según el parámetro de origen
    if request.args.get('from') == 'detail':
        return redirect(url_for(ROUTE_DETALLE, resena_id=resena_id))
    return redirect(url_for(ROUTE_LISTAR))


@bp.route('/<int:resena_id>/rechazar', methods=['POST'])
@login_required
@check(PermissionEnum.REVIEW_UPDATE)
def rechazar_resena(resena_id):
    """
    Rechaza una reseña con un motivo
    """
    try:
        motivo = request.form.get('motivo', '').strip()
        
        if not motivo:
            flash('El motivo de rechazo es obligatorio', 'error')
            if request.args.get('from') == 'detail':
                return redirect(url_for(ROUTE_DETALLE, resena_id=resena_id))
            return redirect(url_for(ROUTE_LISTAR))
        
        if len(motivo) > 200:
            flash('El motivo de rechazo no puede exceder 200 caracteres', 'error')
            if request.args.get('from') == 'detail':
                return redirect(url_for(ROUTE_DETALLE, resena_id=resena_id))
            return redirect(url_for(ROUTE_LISTAR))
        
        moderador_id = session.get('user_id')
        if not moderador_id:
            flash('Error: usuario no autenticado', 'error')
            return redirect(url_for(ROUTE_LISTAR))
        
        Resena.rechazar(resena_id, moderador_id, motivo)
        flash('Reseña rechazada exitosamente', 'success')
        
    except ValueError as e:
        flash(str(e), 'error')
    except Exception as e:
        flash(f'Error al rechazar reseña: {str(e)}', 'error')
    
    # Redirigir según el parámetro de origen
    if request.args.get('from') == 'detail':
        return redirect(url_for(ROUTE_DETALLE, resena_id=resena_id))
    return redirect(url_for(ROUTE_LISTAR))



@bp.route('/<int:resena_id>/eliminar', methods=['POST'])
@login_required
@check(PermissionEnum.REVIEW_DELETE)
def eliminar_resena(resena_id):
    """
    Elimina una reseña permanentemente
    """
    try:
        Resena.eliminar(resena_id)
        flash('Reseña eliminada exitosamente', 'success')
        
    except ValueError as e:
        flash(str(e), 'error')
    except Exception as e:
        flash(f'Error al eliminar reseña: {str(e)}', 'error')
    
    return redirect(url_for(ROUTE_LISTAR))
