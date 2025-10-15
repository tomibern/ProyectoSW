from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from src.core.board.tag import Tag
from typing import List
from src.core.board.permissions import PermissionEnum
from src.web.handlers.auth import login_required, check

bp = Blueprint('tag', __name__, url_prefix='/tags')

# Constantes
TAG_LIST_TEMPLATE = 'tags/list.html'
TAG_CREATE_TEMPLATE = 'tags/create.html'
TAG_EDIT_TEMPLATE = 'tags/edit.html'
TAG_DETAIL_TEMPLATE = 'tags/detail.html'
TAG_LIST_ROUTE = 'tag.list_tags'
TAG_NOT_FOUND_MSG = 'Tag no encontrado'

@bp.route('/',methods=['GET'])
@login_required
@check(PermissionEnum.TAG_READ)
def list_tags():
    """
    Lista todos los tags con paginación y ordenamiento.
    """
    try:
        # Obtener parámetros de la URL
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 25, type=int)
        order_by = request.args.get('order_by', 'nombre')
        order_direction = request.args.get('order_direction', 'asc')
        search = request.args.get('search', '').strip()
        
        # Validar parámetros
        if order_by not in ['nombre', 'fecha_creacion']:
            order_by = 'nombre'
        if order_direction not in ['asc', 'desc']:
            order_direction = 'asc'
        per_page = min(max(per_page, 1), 25)  # Entre 1 y 25
        
        # Obtener tags paginados
        if search:
            # Si hay búsqueda, usar método de búsqueda
            tags = Tag.search_by_nombre(search)
            pagination_data = {
                'tags': tags,
                'total': len(tags),
                'pages': 1,
                'current_page': 1,
                'per_page': len(tags),
                'has_prev': False,
                'has_next': False,
                'prev_num': None,
                'next_num': None
            }
        else:
            # Sin búsqueda, usar paginación normal
            pagination_data = Tag.get_all_paginated(
                page=page,
                per_page=per_page,
                order_by=order_by,
                order_direction=order_direction
            )
        
        return render_template(
            TAG_LIST_TEMPLATE,
            **pagination_data,
            search=search,
            order_by=order_by,
            order_direction=order_direction
        )
        
    except Exception as e:
        # Mostrar el error específico
        return f"Error: {str(e)}"

@bp.route('/create', methods=['GET'])
@login_required
@check(PermissionEnum.TAG_CREATE)
def create_tag():
    """
    Muestra el formulario de creación de tag.
    """
    return render_template(TAG_CREATE_TEMPLATE)

@bp.route('/create', methods=['POST'])
@login_required
@check(PermissionEnum.TAG_CREATE)
def create_tag_post():
    """
    Procesa el formulario de creación de tag.
    """
    try:
        nombre = request.form.get('nombre', '').strip()
        
        if not nombre:
            return render_template(TAG_CREATE_TEMPLATE, error="El nombre es obligatorio")
        
        # Crear el tag
        tag = Tag.create(nombre)
        flash(f'Tag "{tag.nombre}" creado exitosamente', 'success')
        return redirect(url_for(TAG_LIST_ROUTE))
        
    except ValueError as e:
        return render_template(TAG_CREATE_TEMPLATE, error=str(e), nombre=nombre)
    except Exception as e:
        return render_template(TAG_CREATE_TEMPLATE, error=f"Error al crear tag: {str(e)}", nombre=nombre)

@bp.route('/edit/<int:tag_id>', methods=['GET'])
@login_required
@check(PermissionEnum.TAG_UPDATE)
def edit_tag(tag_id):
    """
    Muestra el formulario de edición de tag.
    """
    try:
        tag = Tag.find_by_id(tag_id)
        if not tag:
            flash(TAG_NOT_FOUND_MSG, 'error')
            return redirect(url_for(TAG_LIST_ROUTE))
        
        return render_template(TAG_EDIT_TEMPLATE, tag=tag)
        
    except Exception as e:
        flash(f'Error al cargar tag: {str(e)}', 'error')
        return redirect(url_for(TAG_LIST_ROUTE))

@bp.route('/edit/<int:tag_id>', methods=['POST'])
@login_required
@check(PermissionEnum.TAG_UPDATE)
def edit_tag_post(tag_id):
    """
    Procesa el formulario de edición de tag.
    """
    try:
        tag = Tag.find_by_id(tag_id)
        if not tag:
            flash(TAG_NOT_FOUND_MSG, 'error')
            return redirect(url_for(TAG_LIST_ROUTE))
        
        nombre = request.form.get('nombre', '').strip()
        
        if not nombre:
            return render_template(TAG_EDIT_TEMPLATE, tag=tag, error="El nombre es obligatorio")
        
        if len(nombre) < 3 or len(nombre) > 50:
            return render_template(TAG_EDIT_TEMPLATE, tag=tag, error="El nombre debe tener entre 3 y 50 caracteres")
        
        # Actualizar el tag
        tag.update(nombre)
        flash(f'Tag "{tag.nombre}" actualizado exitosamente', 'success')
        return redirect(url_for(TAG_LIST_ROUTE))
        
    except ValueError as e:
        return render_template(TAG_EDIT_TEMPLATE, tag=tag, error=str(e))
    except Exception as e:
        return render_template(TAG_EDIT_TEMPLATE, tag=tag, error=f"Error al actualizar tag: {str(e)}")

@bp.route('/delete/<int:tag_id>', methods=['POST'])
@login_required
@check(PermissionEnum.TAG_DELETE)
def delete_tag(tag_id):
    """
    Elimina un tag.
    """
    try:
        if Tag.delete_by_id(tag_id):
            flash('Tag eliminado exitosamente', 'success')
        else:
            flash(TAG_NOT_FOUND_MSG, 'error')
            
    except ValueError as e:
        flash(str(e), 'error')
    except Exception as e:
        flash(f'Error al eliminar tag: {str(e)}', 'error')
    
    return redirect(url_for(TAG_LIST_ROUTE))

@bp.route('/<int:tag_id>', methods=['GET'])
@login_required
@check(PermissionEnum.TAG_READ)
def detail_tag(tag_id):
    """
    Muestra los detalles de un tag y los sitios asociados.
    """
    try:
        from sqlalchemy.orm import joinedload
        from src.core.database import db
        from src.core.board.tag import Tag
        
        # Obtener el tag con sus sitios cargados
        tag = db.session.query(Tag).options(joinedload(Tag.sitios)).filter(Tag.id == tag_id).first()
        
        if not tag:
            flash(TAG_NOT_FOUND_MSG, 'error')
            return redirect(url_for(TAG_LIST_ROUTE))
        
        return render_template(TAG_DETAIL_TEMPLATE, tag=tag)
        
    except Exception as e:
        flash(f'Error al cargar detalles del tag: {str(e)}', 'error')
        return redirect(url_for(TAG_LIST_ROUTE))
