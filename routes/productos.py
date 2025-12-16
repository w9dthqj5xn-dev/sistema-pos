from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from models.producto import Producto
from models.inventario import Inventario
from extensions import db
from sqlalchemy import or_

productos_bp = Blueprint('productos', __name__, url_prefix='/productos')

@productos_bp.route('/')
@login_required
def lista():
    """Listar todos los productos"""
    page = request.args.get('page', 1, type=int)
    busqueda = request.args.get('q', '')
    categoria = request.args.get('categoria', '')
    
    query = Producto.query
    
    if busqueda:
        query = query.filter(
            or_(
                Producto.codigo.ilike(f'%{busqueda}%'),
                Producto.nombre.ilike(f'%{busqueda}%')
            )
        )
    
    if categoria:
        query = query.filter_by(categoria=categoria)
    
    productos = query.filter_by(activo=True).order_by(Producto.nombre).paginate(
        page=page, per_page=20, error_out=False
    )
    
    # Obtener categorías únicas
    categorias = db.session.query(Producto.categoria).distinct().filter(
        Producto.categoria.isnot(None),
        Producto.activo == True
    ).all()
    categorias = [c[0] for c in categorias if c[0]]
    
    return render_template('productos/lista.html', 
                         productos=productos, 
                         categorias=categorias,
                         busqueda=busqueda,
                         categoria_filtro=categoria)

@productos_bp.route('/crear', methods=['GET', 'POST'])
@login_required
def crear():
    """Crear nuevo producto"""
    if not current_user.is_gerente():
        flash('No tienes permisos para crear productos.', 'danger')
        return redirect(url_for('productos.lista'))
    
    if request.method == 'POST':
        codigo = request.form.get('codigo', '').strip()
        nombre = request.form.get('nombre', '').strip()
        descripcion = request.form.get('descripcion', '').strip()
        categoria = request.form.get('categoria', '').strip()
        precio_compra = float(request.form.get('precio_compra', 0))
        precio_venta = float(request.form.get('precio_venta', 0))
        aplica_itbis = request.form.get('aplica_itbis') == 'on'
        stock_minimo = int(request.form.get('stock_minimo', 10))
        unidad_medida = request.form.get('unidad_medida', 'unidad').strip()
        stock_inicial = int(request.form.get('stock_inicial', 0))
        
        # Validaciones
        if not codigo or not nombre:
            flash('Código y nombre son requeridos.', 'danger')
            return redirect(url_for('productos.crear'))
        
        if Producto.query.filter_by(codigo=codigo).first():
            flash(f'El código {codigo} ya existe.', 'danger')
            return redirect(url_for('productos.crear'))
        
        if precio_venta < precio_compra:
            flash('El precio de venta no puede ser menor al precio de compra.', 'warning')
        
        # Crear producto
        producto = Producto(
            codigo=codigo,
            nombre=nombre,
            descripcion=descripcion,
            categoria=categoria,
            precio_compra=precio_compra,
            precio_venta=precio_venta,
            aplica_itbis=aplica_itbis,
            stock_minimo=stock_minimo,
            unidad_medida=unidad_medida
        )
        
        db.session.add(producto)
        db.session.flush()  # Para obtener el ID
        
        # Crear inventario inicial
        inventario = Inventario(
            producto_id=producto.id,
            cantidad=stock_inicial
        )
        db.session.add(inventario)
        
        # Registrar movimiento si hay stock inicial
        if stock_inicial > 0:
            from models.inventario import MovimientoInventario
            movimiento = MovimientoInventario(
                producto_id=producto.id,
                tipo='entrada',
                cantidad=stock_inicial,
                motivo='Stock inicial',
                usuario_id=current_user.id
            )
            db.session.add(movimiento)
        
        db.session.commit()
        
        flash(f'Producto {codigo} creado exitosamente.', 'success')
        return redirect(url_for('productos.lista'))
    
    # Generar código sugerido
    ultimo_producto = Producto.query.order_by(Producto.id.desc()).first()
    if ultimo_producto and ultimo_producto.codigo.isdigit():
        codigo_sugerido = str(int(ultimo_producto.codigo) + 1).zfill(len(ultimo_producto.codigo))
    else:
        codigo_sugerido = '001'
    
    return render_template('productos/crear.html', codigo_sugerido=codigo_sugerido)

@productos_bp.route('/<int:id>/editar', methods=['GET', 'POST'])
@login_required
def editar(id):
    """Editar producto existente"""
    if not current_user.is_gerente():
        flash('No tienes permisos para editar productos.', 'danger')
        return redirect(url_for('productos.lista'))
    
    producto = Producto.query.get_or_404(id)
    
    if request.method == 'POST':
        producto.nombre = request.form.get('nombre', '').strip()
        producto.descripcion = request.form.get('descripcion', '').strip()
        producto.categoria = request.form.get('categoria', '').strip()
        producto.precio_compra = float(request.form.get('precio_compra', 0))
        producto.precio_venta = float(request.form.get('precio_venta', 0))
        producto.aplica_itbis = request.form.get('aplica_itbis') == 'on'
        producto.stock_minimo = int(request.form.get('stock_minimo', 10))
        producto.unidad_medida = request.form.get('unidad_medida', 'unidad').strip()
        
        if producto.precio_venta < producto.precio_compra:
            flash('El precio de venta no puede ser menor al precio de compra.', 'warning')
        
        db.session.commit()
        
        flash(f'Producto {producto.codigo} actualizado exitosamente.', 'success')
        return redirect(url_for('productos.lista'))
    
    return render_template('productos/editar.html', producto=producto)

@productos_bp.route('/<int:id>/eliminar', methods=['POST'])
@login_required
def eliminar(id):
    """Desactivar producto"""
    if not current_user.is_admin():
        flash('No tienes permisos para eliminar productos.', 'danger')
        return redirect(url_for('productos.lista'))
    
    producto = Producto.query.get_or_404(id)
    producto.activo = False
    db.session.commit()
    
    flash(f'Producto {producto.codigo} desactivado.', 'success')
    return redirect(url_for('productos.lista'))

@productos_bp.route('/api/buscar')
@login_required
def api_buscar():
    """API para buscar productos (usado en facturación)"""
    q = request.args.get('q', '')
    
    if len(q) < 2:
        return jsonify([])
    
    productos = Producto.query.filter(
        or_(
            Producto.codigo.ilike(f'%{q}%'),
            Producto.nombre.ilike(f'%{q}%')
        ),
        Producto.activo == True
    ).limit(10).all()
    
    resultados = []
    for p in productos:
        resultados.append({
            'id': p.id,
            'codigo': p.codigo,
            'nombre': p.nombre,
            'precio_venta': float(p.precio_venta),
            'aplica_itbis': p.aplica_itbis,
            'stock_actual': p.stock_actual,
            'precio_con_itbis': p.precio_con_itbis
        })
    
    return jsonify(resultados)

@productos_bp.route('/api/<int:id>')
@login_required
def api_detalle(id):
    """API para obtener detalles de un producto"""
    producto = Producto.query.get_or_404(id)
    
    return jsonify({
        'id': producto.id,
        'codigo': producto.codigo,
        'nombre': producto.nombre,
        'precio_venta': float(producto.precio_venta),
        'aplica_itbis': producto.aplica_itbis,
        'stock_actual': producto.stock_actual,
        'precio_con_itbis': producto.precio_con_itbis
    })
