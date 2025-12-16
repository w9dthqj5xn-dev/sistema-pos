from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models.contabilidad import CategoriaContable, MovimientoContable
from extensions import db
from datetime import datetime, timedelta
from sqlalchemy import func

contabilidad_bp = Blueprint('contabilidad', __name__, url_prefix='/contabilidad')

@contabilidad_bp.route('/')
@login_required
def index():
    """Panel principal de contabilidad"""
    if not current_user.is_gerente():
        flash('No tienes permisos para acceder a contabilidad.', 'danger')
        return redirect(url_for('facturas.lista'))
    
    return render_template('contabilidad/index.html')

@contabilidad_bp.route('/movimientos')
@login_required
def movimientos():
    """Listar movimientos contables"""
    if not current_user.is_gerente():
        flash('No tienes permisos para ver movimientos contables.', 'danger')
        return redirect(url_for('facturas.lista'))
    
    page = request.args.get('page', 1, type=int)
    categoria_id = request.args.get('categoria_id', type=int)
    tipo_movimiento = request.args.get('tipo_movimiento', '')
    fecha_desde = request.args.get('fecha_desde', '')
    fecha_hasta = request.args.get('fecha_hasta', '')
    
    query = MovimientoContable.query
    
    if categoria_id:
        query = query.filter_by(categoria_id=categoria_id)
    
    if tipo_movimiento:
        query = query.filter_by(tipo_movimiento=tipo_movimiento)
    
    if fecha_desde:
        try:
            fecha_desde_dt = datetime.strptime(fecha_desde, '%Y-%m-%d')
            query = query.filter(MovimientoContable.fecha >= fecha_desde_dt)
        except:
            pass
    
    if fecha_hasta:
        try:
            fecha_hasta_dt = datetime.strptime(fecha_hasta, '%Y-%m-%d') + timedelta(days=1)
            query = query.filter(MovimientoContable.fecha < fecha_hasta_dt)
        except:
            pass
    
    movimientos = query.order_by(MovimientoContable.fecha.desc()).paginate(
        page=page, per_page=50, error_out=False
    )
    
    # Categorías
    categorias = CategoriaContable.query.filter_by(activa=True).order_by(CategoriaContable.codigo).all()
    
    # Categoria seleccionada
    categoria_seleccionada = None
    if categoria_id:
        categoria_seleccionada = CategoriaContable.query.get(categoria_id)
    
    return render_template('contabilidad/movimientos.html',
                         movimientos=movimientos,
                         categorias=categorias,
                         categoria_seleccionada=categoria_seleccionada,
                         tipo_movimiento_filtro=tipo_movimiento,
                         fecha_desde=fecha_desde,
                         fecha_hasta=fecha_hasta)

@contabilidad_bp.route('/categorias')
@login_required
def categorias():
    """Gestión de categorías contables"""
    if not current_user.is_admin():
        flash('No tienes permisos para gestionar categorías.', 'danger')
        return redirect(url_for('contabilidad.index'))
    
    categorias = CategoriaContable.query.order_by(CategoriaContable.codigo).all()
    
    # Crear categorías por defecto si no existen
    if not categorias:
        categorias_default = [
            CategoriaContable(codigo='1.1', nombre='Efectivo y Equivalentes', tipo='activo', descripcion='Caja y bancos'),
            CategoriaContable(codigo='1.2', nombre='Cuentas por Cobrar', tipo='activo', descripcion='Créditos a clientes'),
            CategoriaContable(codigo='1.3', nombre='Inventario', tipo='activo', descripcion='Productos en stock'),
            CategoriaContable(codigo='2.1', nombre='Cuentas por Pagar', tipo='pasivo', descripcion='Deudas con proveedores'),
            CategoriaContable(codigo='3.1', nombre='Capital', tipo='capital', descripcion='Capital de la empresa'),
            CategoriaContable(codigo='4.1', nombre='Ingresos por Ventas', tipo='ingreso', descripcion='Ventas de productos'),
            CategoriaContable(codigo='5.1', nombre='Costo de Ventas', tipo='gasto', descripcion='Costo de productos vendidos'),
            CategoriaContable(codigo='5.2', nombre='Gastos Operativos', tipo='gasto', descripcion='Gastos de operación'),
        ]
        
        for cat in categorias_default:
            db.session.add(cat)
        db.session.commit()
        
        categorias = CategoriaContable.query.order_by(CategoriaContable.codigo).all()
    
    return render_template('contabilidad/categorias.html', categorias=categorias)

@contabilidad_bp.route('/balance-general')
@login_required
def balance_general():
    """Balance general"""
    if not current_user.is_gerente():
        flash('No tienes permisos para ver el balance general.', 'danger')
        return redirect(url_for('facturas.lista'))
    
    fecha_hasta = request.args.get('fecha_hasta', '')
    
    if not fecha_hasta:
        fecha_hasta = datetime.now().strftime('%Y-%m-%d')
    
    try:
        fecha_hasta_dt = datetime.strptime(fecha_hasta, '%Y-%m-%d') + timedelta(days=1)
    except:
        fecha_hasta_dt = datetime.now() + timedelta(days=1)
    
    # Obtener movimientos por categoría y tipo
    movimientos_por_categoria = db.session.query(
        CategoriaContable.codigo,
        CategoriaContable.nombre,
        CategoriaContable.tipo,
        MovimientoContable.tipo_movimiento,
        func.sum(MovimientoContable.monto).label('total')
    ).join(MovimientoContable, CategoriaContable.id == MovimientoContable.categoria_id)\
     .filter(MovimientoContable.fecha < fecha_hasta_dt)\
     .group_by(
         CategoriaContable.codigo,
         CategoriaContable.nombre,
         CategoriaContable.tipo,
         MovimientoContable.tipo_movimiento
     ).order_by(CategoriaContable.codigo).all()
    
    # Organizar por tipo de cuenta
    activos = {}
    pasivos = {}
    capital = {}
    ingresos = {}
    gastos = {}
    
    for mov in movimientos_por_categoria:
        codigo, nombre, tipo, tipo_mov, total = mov
        
        if tipo == 'activo':
            if codigo not in activos:
                activos[codigo] = {'nombre': nombre, 'debito': 0, 'credito': 0}
            if tipo_mov == 'debito':
                activos[codigo]['debito'] += float(total)
            else:
                activos[codigo]['credito'] += float(total)
        
        elif tipo == 'pasivo':
            if codigo not in pasivos:
                pasivos[codigo] = {'nombre': nombre, 'debito': 0, 'credito': 0}
            if tipo_mov == 'debito':
                pasivos[codigo]['debito'] += float(total)
            else:
                pasivos[codigo]['credito'] += float(total)
        
        elif tipo == 'capital':
            if codigo not in capital:
                capital[codigo] = {'nombre': nombre, 'debito': 0, 'credito': 0}
            if tipo_mov == 'debito':
                capital[codigo]['debito'] += float(total)
            else:
                capital[codigo]['credito'] += float(total)
        
        elif tipo == 'ingreso':
            if codigo not in ingresos:
                ingresos[codigo] = {'nombre': nombre, 'debito': 0, 'credito': 0}
            if tipo_mov == 'debito':
                ingresos[codigo]['debito'] += float(total)
            else:
                ingresos[codigo]['credito'] += float(total)
        
        elif tipo == 'gasto':
            if codigo not in gastos:
                gastos[codigo] = {'nombre': nombre, 'debito': 0, 'credito': 0}
            if tipo_mov == 'debito':
                gastos[codigo]['debito'] += float(total)
            else:
                gastos[codigo]['credito'] += float(total)
    
    # Calcular saldos
    for cat in activos.values():
        cat['saldo'] = cat['debito'] - cat['credito']
    
    for cat in pasivos.values():
        cat['saldo'] = cat['credito'] - cat['debito']
    
    for cat in capital.values():
        cat['saldo'] = cat['credito'] - cat['debito']
    
    for cat in ingresos.values():
        cat['saldo'] = cat['credito'] - cat['debito']
    
    for cat in gastos.values():
        cat['saldo'] = cat['debito'] - cat['credito']
    
    # Totales
    total_activos = sum(cat['saldo'] for cat in activos.values())
    total_pasivos = sum(cat['saldo'] for cat in pasivos.values())
    total_capital = sum(cat['saldo'] for cat in capital.values())
    total_ingresos = sum(cat['saldo'] for cat in ingresos.values())
    total_gastos = sum(cat['saldo'] for cat in gastos.values())
    
    utilidad = total_ingresos - total_gastos
    
    return render_template('contabilidad/balance_general.html',
                         activos=activos,
                         pasivos=pasivos,
                         capital=capital,
                         ingresos=ingresos,
                         gastos=gastos,
                         total_activos=total_activos,
                         total_pasivos=total_pasivos,
                         total_capital=total_capital,
                         total_ingresos=total_ingresos,
                         total_gastos=total_gastos,
                         utilidad=utilidad,
                         fecha_hasta=fecha_hasta)
