from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models.producto import Producto
from models.inventario import Inventario, MovimientoInventario
from extensions import db
from datetime import datetime, timedelta

inventario_bp = Blueprint('inventario', __name__, url_prefix='/inventario')

@inventario_bp.route('/')
@login_required
def lista():
    """Listar inventario"""
    page = request.args.get('page', 1, type=int)
    busqueda = request.args.get('q', '')
    categoria = request.args.get('categoria', '')
    filtro = request.args.get('filtro', '')  # bajo_stock, sin_stock
    
    query = db.session.query(Producto, Inventario).join(
        Inventario, Producto.id == Inventario.producto_id
    ).filter(Producto.activo == True)
    
    if busqueda:
        query = query.filter(
            (Producto.codigo.ilike(f'%{busqueda}%')) |
            (Producto.nombre.ilike(f'%{busqueda}%'))
        )
    
    if categoria:
        query = query.filter(Producto.categoria == categoria)
    
    if filtro == 'bajo_stock':
        query = query.filter(Inventario.cantidad <= Producto.stock_minimo)
    elif filtro == 'sin_stock':
        query = query.filter(Inventario.cantidad == 0)
    
    inventario = query.order_by(Producto.nombre).paginate(
        page=page, per_page=20, error_out=False
    )
    
    # Categorías
    categorias = db.session.query(Producto.categoria).distinct().filter(
        Producto.categoria.isnot(None),
        Producto.activo == True
    ).all()
    categorias = [c[0] for c in categorias if c[0]]
    
    return render_template('inventario/lista.html', 
                         inventario=inventario,
                         categorias=categorias,
                         busqueda=busqueda,
                         categoria_filtro=categoria,
                         filtro=filtro)

@inventario_bp.route('/ajustar/<int:producto_id>', methods=['GET', 'POST'])
@login_required
def ajustar(producto_id):
    """Ajustar inventario de un producto"""
    if not current_user.is_gerente():
        flash('No tienes permisos para ajustar inventario.', 'danger')
        return redirect(url_for('inventario.lista'))
    
    producto = Producto.query.get_or_404(producto_id)
    inventario = Inventario.query.filter_by(producto_id=producto_id).first()
    
    if not inventario:
        inventario = Inventario(producto_id=producto_id, cantidad=0)
        db.session.add(inventario)
        db.session.commit()
    
    if request.method == 'POST':
        nueva_cantidad = int(request.form.get('nueva_cantidad', 0))
        motivo = request.form.get('motivo', '').strip()
        observaciones = request.form.get('observaciones', '').strip()
        
        if nueva_cantidad < 0:
            flash('La cantidad no puede ser negativa.', 'danger')
            return redirect(url_for('inventario.ajustar', producto_id=producto_id))
        
        if not motivo:
            flash('Debes especificar un motivo para el ajuste.', 'danger')
            return redirect(url_for('inventario.ajustar', producto_id=producto_id))
        
        # Ajustar cantidad y registrar movimiento
        inventario.ajustar_cantidad(nueva_cantidad, motivo, current_user.id)
        
        # Agregar observaciones al último movimiento
        if observaciones:
            ultimo_mov = MovimientoInventario.query.filter_by(
                producto_id=producto_id
            ).order_by(MovimientoInventario.fecha.desc()).first()
            if ultimo_mov:
                ultimo_mov.observaciones = observaciones
        
        db.session.commit()
        
        flash(f'Inventario de {producto.nombre} ajustado exitosamente.', 'success')
        return redirect(url_for('inventario.lista'))
    
    return render_template('inventario/ajustar.html', producto=producto, inventario=inventario)

@inventario_bp.route('/movimientos')
@login_required
def movimientos():
    """Ver movimientos de inventario"""
    page = request.args.get('page', 1, type=int)
    producto_id = request.args.get('producto_id', type=int)
    tipo = request.args.get('tipo', '')
    fecha_desde = request.args.get('fecha_desde', '')
    fecha_hasta = request.args.get('fecha_hasta', '')
    
    query = MovimientoInventario.query
    
    if producto_id:
        query = query.filter_by(producto_id=producto_id)
    
    if tipo:
        query = query.filter_by(tipo=tipo)
    
    if fecha_desde:
        try:
            fecha_desde_dt = datetime.strptime(fecha_desde, '%Y-%m-%d')
            query = query.filter(MovimientoInventario.fecha >= fecha_desde_dt)
        except:
            pass
    
    if fecha_hasta:
        try:
            fecha_hasta_dt = datetime.strptime(fecha_hasta, '%Y-%m-%d') + timedelta(days=1)
            query = query.filter(MovimientoInventario.fecha < fecha_hasta_dt)
        except:
            pass
    
    movimientos = query.order_by(MovimientoInventario.fecha.desc()).paginate(
        page=page, per_page=50, error_out=False
    )
    
    # Producto seleccionado
    producto_seleccionado = None
    if producto_id:
        producto_seleccionado = Producto.query.get(producto_id)
    
    return render_template('inventario/movimientos.html', 
                         movimientos=movimientos,
                         producto_seleccionado=producto_seleccionado,
                         tipo_filtro=tipo,
                         fecha_desde=fecha_desde,
                         fecha_hasta=fecha_hasta)

@inventario_bp.route('/alertas')
@login_required
def alertas():
    """Ver alertas de stock bajo"""
    # Productos con stock bajo
    productos_bajo_stock = db.session.query(Producto, Inventario).join(
        Inventario, Producto.id == Inventario.producto_id
    ).filter(
        Producto.activo == True,
        Inventario.cantidad <= Producto.stock_minimo
    ).order_by(Inventario.cantidad).all()
    
    # Productos sin stock
    productos_sin_stock = db.session.query(Producto, Inventario).join(
        Inventario, Producto.id == Inventario.producto_id
    ).filter(
        Producto.activo == True,
        Inventario.cantidad == 0
    ).order_by(Producto.nombre).all()
    
    return render_template('inventario/alertas.html',
                         productos_bajo_stock=productos_bajo_stock,
                         productos_sin_stock=productos_sin_stock)
