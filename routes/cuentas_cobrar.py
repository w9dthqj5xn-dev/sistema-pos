from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models.cuenta_cobrar import CuentaCobrar, PagoCuenta
from models.contabilidad import MovimientoContable
from extensions import db
from datetime import datetime, timedelta

cuentas_cobrar_bp = Blueprint('cuentas_cobrar', __name__, url_prefix='/cuentas-cobrar')

@cuentas_cobrar_bp.route('/')
@login_required
def lista():
    """Listar cuentas por cobrar"""
    page = request.args.get('page', 1, type=int)
    estado = request.args.get('estado', '')
    busqueda = request.args.get('q', '')
    
    query = CuentaCobrar.query
    
    if estado:
        query = query.filter_by(estado=estado)
    
    if busqueda:
        query = query.filter(CuentaCobrar.cliente_nombre.ilike(f'%{busqueda}%'))
    
    cuentas = query.order_by(CuentaCobrar.fecha_vencimiento).paginate(
        page=page, per_page=20, error_out=False
    )
    
    # Actualizar estados
    for cuenta in CuentaCobrar.query.filter(CuentaCobrar.estado.in_(['pendiente', 'vencida'])):
        cuenta.actualizar_estado()
    db.session.commit()
    
    # Estadísticas
    total_pendiente = db.session.query(db.func.sum(CuentaCobrar.saldo_pendiente)).filter(
        CuentaCobrar.estado.in_(['pendiente', 'vencida'])
    ).scalar() or 0
    
    total_vencido = db.session.query(db.func.sum(CuentaCobrar.saldo_pendiente)).filter(
        CuentaCobrar.estado == 'vencida'
    ).scalar() or 0
    
    return render_template('cuentas_cobrar/lista.html', 
                         cuentas=cuentas,
                         estado_filtro=estado,
                         busqueda=busqueda,
                         total_pendiente=total_pendiente,
                         total_vencido=total_vencido)

@cuentas_cobrar_bp.route('/<int:id>')
@login_required
def ver(id):
    """Ver detalle de cuenta por cobrar"""
    cuenta = CuentaCobrar.query.get_or_404(id)
    cuenta.actualizar_estado()
    db.session.commit()
    
    return render_template('cuentas_cobrar/ver.html', cuenta=cuenta)

@cuentas_cobrar_bp.route('/<int:id>/pagar', methods=['GET', 'POST'])
@login_required
def pagar(id):
    """Registrar pago de cuenta"""
    if not current_user.puede_facturar():
        flash('No tienes permisos para registrar pagos.', 'danger')
        return redirect(url_for('cuentas_cobrar.ver', id=id))
    
    cuenta = CuentaCobrar.query.get_or_404(id)
    
    if cuenta.estado == 'pagada':
        flash('Esta cuenta ya está pagada.', 'info')
        return redirect(url_for('cuentas_cobrar.ver', id=id))
    
    if cuenta.estado == 'anulada':
        flash('No se puede registrar pagos en una cuenta anulada.', 'danger')
        return redirect(url_for('cuentas_cobrar.ver', id=id))
    
    if request.method == 'POST':
        monto = float(request.form.get('monto', 0))
        metodo_pago = request.form.get('metodo_pago', 'efectivo')
        referencia = request.form.get('referencia', '').strip()
        observaciones = request.form.get('observaciones', '').strip()
        
        if monto <= 0:
            flash('El monto debe ser mayor a cero.', 'danger')
            return redirect(url_for('cuentas_cobrar.pagar', id=id))
        
        if monto > float(cuenta.saldo_pendiente):
            flash('El monto excede el saldo pendiente.', 'danger')
            return redirect(url_for('cuentas_cobrar.pagar', id=id))
        
        # Registrar pago
        exito, mensaje = cuenta.registrar_pago(monto, metodo_pago, referencia, observaciones)
        
        if exito:
            # Registrar movimientos contables
            ultimo_pago = cuenta.pagos.order_by(PagoCuenta.fecha.desc()).first()
            if ultimo_pago:
                movimientos = MovimientoContable.registrar_pago_cuenta(ultimo_pago, current_user.id)
                for mov in movimientos:
                    db.session.add(mov)
            
            db.session.commit()
            flash(mensaje, 'success')
            return redirect(url_for('cuentas_cobrar.ver', id=id))
        else:
            flash(mensaje, 'danger')
    
    return render_template('cuentas_cobrar/pagar.html', cuenta=cuenta)

@cuentas_cobrar_bp.route('/vencidas')
@login_required
def vencidas():
    """Listar cuentas vencidas"""
    page = request.args.get('page', 1, type=int)
    
    # Actualizar estados primero
    for cuenta in CuentaCobrar.query.filter(CuentaCobrar.estado.in_(['pendiente', 'vencida'])):
        cuenta.actualizar_estado()
    db.session.commit()
    
    cuentas = CuentaCobrar.query.filter_by(estado='vencida').order_by(
        CuentaCobrar.fecha_vencimiento
    ).paginate(page=page, per_page=20, error_out=False)
    
    total_vencido = db.session.query(db.func.sum(CuentaCobrar.saldo_pendiente)).filter(
        CuentaCobrar.estado == 'vencida'
    ).scalar() or 0
    
    return render_template('cuentas_cobrar/vencidas.html', 
                         cuentas=cuentas,
                         total_vencido=total_vencido)
