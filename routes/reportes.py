from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models.producto import Producto
from models.inventario import Inventario, MovimientoInventario
from models.factura import Factura, DetalleFactura
from models.cuenta_cobrar import CuentaCobrar
from models.cierre_caja import CierreCaja
from extensions import db
from datetime import datetime, timedelta
from sqlalchemy import func, desc

reportes_bp = Blueprint('reportes', __name__, url_prefix='/reportes')

@reportes_bp.route('/')
@login_required
def index():
    """Panel principal de reportes"""
    return render_template('reportes/index.html')

@reportes_bp.route('/inventario')
@login_required
def inventario():
    """Reporte de inventario"""
    categoria = request.args.get('categoria', '')
    
    query = db.session.query(
        Producto, 
        Inventario,
        func.sum(Inventario.cantidad * Producto.precio_compra).label('valor_compra'),
        func.sum(Inventario.cantidad * Producto.precio_venta).label('valor_venta')
    ).join(Inventario, Producto.id == Inventario.producto_id).filter(
        Producto.activo == True
    )
    
    if categoria:
        query = query.filter(Producto.categoria == categoria)
    
    productos = query.group_by(Producto.id, Inventario.id).order_by(Producto.nombre).all()
    
    # Totales
    total_productos = len(productos)
    total_valor_compra = sum(float(p.valor_compra or 0) for p in productos)
    total_valor_venta = sum(float(p.valor_venta or 0) for p in productos)
    total_unidades = sum(p.Inventario.cantidad for p in productos)
    
    # Productos con stock bajo
    productos_bajo_stock = sum(1 for p in productos if p.Inventario.cantidad <= p.Producto.stock_minimo)
    
    # Categorías
    categorias = db.session.query(Producto.categoria).distinct().filter(
        Producto.categoria.isnot(None),
        Producto.activo == True
    ).all()
    categorias = [c[0] for c in categorias if c[0]]
    
    return render_template('reportes/inventario.html',
                         productos=productos,
                         categorias=categorias,
                         categoria_filtro=categoria,
                         total_productos=total_productos,
                         total_valor_compra=total_valor_compra,
                         total_valor_venta=total_valor_venta,
                         total_unidades=total_unidades,
                         productos_bajo_stock=productos_bajo_stock)

@reportes_bp.route('/ventas')
@login_required
def ventas():
    """Reporte de ventas"""
    fecha_desde = request.args.get('fecha_desde', '')
    fecha_hasta = request.args.get('fecha_hasta', '')
    metodo_pago = request.args.get('metodo_pago', '')
    
    # Fechas por defecto: último mes hasta hoy
    if not fecha_desde:
        fecha_desde = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
    if not fecha_hasta:
        fecha_hasta = datetime.now().strftime('%Y-%m-%d')
    
    # Convertir fechas
    try:
        fecha_desde_dt = datetime.strptime(fecha_desde, '%Y-%m-%d')
        fecha_hasta_dt = datetime.strptime(fecha_hasta, '%Y-%m-%d') + timedelta(days=1)
    except:
        fecha_desde_dt = datetime.now() - timedelta(days=30)
        fecha_hasta_dt = datetime.now() + timedelta(days=1)
    
    query = Factura.query.filter(
        Factura.estado != 'anulada',
        Factura.fecha >= fecha_desde_dt,
        Factura.fecha < fecha_hasta_dt
    )
    
    if metodo_pago:
        query = query.filter_by(metodo_pago=metodo_pago)
    
    facturas = query.order_by(Factura.fecha.desc()).all()
    
    # Estadísticas
    total_facturas = len(facturas)
    total_ventas = sum(float(f.total) for f in facturas)
    total_itbis = sum(float(f.itbis) for f in facturas)
    total_descuentos = sum(float(f.descuento) for f in facturas)
    promedio_venta = total_ventas / total_facturas if total_facturas > 0 else 0
    
    # Por método de pago
    ventas_por_metodo = db.session.query(
        Factura.metodo_pago,
        func.count(Factura.id).label('cantidad'),
        func.sum(Factura.total).label('total')
    ).filter(
        Factura.estado != 'anulada',
        Factura.fecha >= fecha_desde_dt,
        Factura.fecha < fecha_hasta_dt
    ).group_by(Factura.metodo_pago).all()
    
    # Ventas por día
    ventas_por_dia = db.session.query(
        func.date(Factura.fecha).label('fecha'),
        func.count(Factura.id).label('cantidad'),
        func.sum(Factura.total).label('total')
    ).filter(
        Factura.estado != 'anulada',
        Factura.fecha >= fecha_desde_dt,
        Factura.fecha < fecha_hasta_dt
    ).group_by(func.date(Factura.fecha)).order_by('fecha').all()
    
    return render_template('reportes/ventas.html',
                         facturas=facturas,
                         fecha_desde=fecha_desde,
                         fecha_hasta=fecha_hasta,
                         metodo_pago=metodo_pago,
                         total_facturas=total_facturas,
                         total_ventas=total_ventas,
                         total_itbis=total_itbis,
                         total_descuentos=total_descuentos,
                         promedio_venta=promedio_venta,
                         ventas_por_metodo=ventas_por_metodo,
                         ventas_por_dia=ventas_por_dia)

@reportes_bp.route('/cuentas-cobrar')
@login_required
def cuentas_cobrar():
    """Reporte de cuentas por cobrar"""
    estado = request.args.get('estado', '')
    
    query = CuentaCobrar.query
    
    if estado:
        query = query.filter_by(estado=estado)
    
    cuentas = query.order_by(CuentaCobrar.fecha_vencimiento).all()
    
    # Actualizar estados
    for cuenta in cuentas:
        cuenta.actualizar_estado()
    db.session.commit()
    
    # Estadísticas
    total_cuentas = len(cuentas)
    total_por_cobrar = sum(float(c.saldo_pendiente) for c in cuentas if c.estado in ['pendiente', 'vencida'])
    total_vencido = sum(float(c.saldo_pendiente) for c in cuentas if c.estado == 'vencida')
    total_pagado = sum(float(c.monto_pagado) for c in cuentas)
    
    # Por estado
    cuentas_por_estado = db.session.query(
        CuentaCobrar.estado,
        func.count(CuentaCobrar.id).label('cantidad'),
        func.sum(CuentaCobrar.saldo_pendiente).label('saldo')
    ).group_by(CuentaCobrar.estado).all()
    
    # Antigüedad
    cuentas_vencidas_antiguedad = []
    for cuenta in cuentas:
        if cuenta.esta_vencida:
            cuentas_vencidas_antiguedad.append({
                'cuenta': cuenta,
                'dias_vencidos': cuenta.dias_vencidos
            })
    cuentas_vencidas_antiguedad.sort(key=lambda x: x['dias_vencidos'], reverse=True)
    
    # Calcular estadísticas adicionales
    total_pendiente = sum(float(c.saldo_pendiente) for c in cuentas if c.estado != 'pagada')
    cuentas_vencidas = sum(1 for c in cuentas if c.estado == 'vencida')
    cuentas_al_dia = sum(1 for c in cuentas if c.estado == 'pendiente')
    
    return render_template('reportes/cuentas_cobrar.html',
                         cuentas=cuentas,
                         estado_filtro=estado,
                         total_cuentas=total_cuentas,
                         total_por_cobrar=total_por_cobrar,
                         total_vencido=total_vencido,
                         total_pagado=total_pagado,
                         total_pendiente=total_pendiente,
                         cuentas_vencidas=cuentas_vencidas,
                         cuentas_al_dia=cuentas_al_dia,
                         cuentas_por_estado=cuentas_por_estado,
                         cuentas_vencidas_antiguedad=cuentas_vencidas_antiguedad)

@reportes_bp.route('/productos-mas-vendidos')
@login_required
def productos_mas_vendidos():
    """Reporte de productos más vendidos"""
    fecha_desde = request.args.get('fecha_desde', '')
    fecha_hasta = request.args.get('fecha_hasta', '')
    limite = request.args.get('limite', 20, type=int)
    
    # Fechas por defecto: último mes
    if not fecha_desde:
        fecha_desde = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
    if not fecha_hasta:
        fecha_hasta = datetime.now().strftime('%Y-%m-%d')
    
    try:
        fecha_desde_dt = datetime.strptime(fecha_desde, '%Y-%m-%d')
        fecha_hasta_dt = datetime.strptime(fecha_hasta, '%Y-%m-%d') + timedelta(days=1)
    except:
        fecha_desde_dt = datetime.now() - timedelta(days=30)
        fecha_hasta_dt = datetime.now()
    
    # Productos más vendidos
    productos_vendidos = db.session.query(
        Producto.id,
        Producto.codigo,
        Producto.nombre,
        func.sum(DetalleFactura.cantidad).label('cantidad_vendida'),
        func.sum(DetalleFactura.total).label('total_vendido'),
        func.count(func.distinct(DetalleFactura.factura_id)).label('num_facturas')
    ).join(DetalleFactura, Producto.id == DetalleFactura.producto_id)\
     .join(Factura, DetalleFactura.factura_id == Factura.id)\
     .filter(
         Factura.estado != 'anulada',
         Factura.fecha >= fecha_desde_dt,
         Factura.fecha < fecha_hasta_dt
     ).group_by(Producto.id, Producto.codigo, Producto.nombre)\
      .order_by(desc('cantidad_vendida'))\
      .limit(limite).all()
    
    # Convertir a formato más amigable para el template
    productos = []
    for p in productos_vendidos:
        productos.append({
            'nombre': p.nombre,
            'codigo': p.codigo,
            'cantidad_vendida': int(p.cantidad_vendida),
            'total_ventas': float(p.total_vendido),
            'precio_promedio': float(p.total_vendido) / int(p.cantidad_vendida) if p.cantidad_vendida > 0 else 0
        })
    
    return render_template('reportes/productos_mas_vendidos.html',
                         productos=productos,
                         fecha_desde=fecha_desde,
                         fecha_hasta=fecha_hasta,
                         limite=limite)
