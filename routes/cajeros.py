from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models.cierre_caja import CierreCaja, MovimientoCaja
from extensions import db
from datetime import datetime, timedelta

cajeros_bp = Blueprint('cajeros', __name__, url_prefix='/caja')

@cajeros_bp.route('/')
@login_required
def index():
    """Panel principal de caja"""
    # Verificar si hay caja abierta para el usuario
    caja_abierta = CierreCaja.query.filter_by(
        cajero_id=current_user.id,
        estado='abierta'
    ).first()
    
    return render_template('caja/index.html', caja_abierta=caja_abierta)

@cajeros_bp.route('/abrir', methods=['GET', 'POST'])
@login_required
def abrir():
    """Abrir caja"""
    if not current_user.puede_facturar():
        flash('No tienes permisos para abrir caja.', 'danger')
        return redirect(url_for('cajeros.index'))
    
    # Verificar si ya hay caja abierta
    caja_abierta = CierreCaja.query.filter_by(
        cajero_id=current_user.id,
        estado='abierta'
    ).first()
    
    if caja_abierta:
        flash('Ya tienes una caja abierta.', 'warning')
        return redirect(url_for('cajeros.index'))
    
    if request.method == 'POST':
        monto_inicial = float(request.form.get('monto_inicial', 0))
        observaciones = request.form.get('observaciones', '').strip()
        
        if monto_inicial < 0:
            flash('El monto inicial no puede ser negativo.', 'danger')
            return redirect(url_for('cajeros.abrir'))
        
        cierre, mensaje = CierreCaja.abrir_caja(current_user.id, monto_inicial)
        
        if cierre:
            cierre.observaciones = observaciones
            db.session.add(cierre)
            db.session.commit()
            
            flash(mensaje, 'success')
            return redirect(url_for('cajeros.index'))
        else:
            flash(mensaje, 'danger')
    
    return render_template('caja/abrir.html')

@cajeros_bp.route('/cerrar', methods=['GET', 'POST'])
@login_required
def cerrar():
    """Cerrar caja"""
    if not current_user.puede_facturar():
        flash('No tienes permisos para cerrar caja.', 'danger')
        return redirect(url_for('cajeros.index'))
    
    caja_abierta = CierreCaja.query.filter_by(
        cajero_id=current_user.id,
        estado='abierta'
    ).first()
    
    if not caja_abierta:
        flash('No tienes una caja abierta.', 'warning')
        return redirect(url_for('cajeros.index'))
    
    if request.method == 'POST':
        monto_contado = float(request.form.get('monto_contado', 0))
        observaciones = request.form.get('observaciones', '').strip()
        
        if monto_contado < 0:
            flash('El monto contado no puede ser negativo.', 'danger')
            return redirect(url_for('cajeros.cerrar'))
        
        exito, mensaje = caja_abierta.cerrar_caja(monto_contado, observaciones)
        
        if exito:
            db.session.commit()
            flash(mensaje, 'success')
            return redirect(url_for('cajeros.ver_cierre', id=caja_abierta.id))
        else:
            flash(mensaje, 'danger')
    
    return render_template('caja/cerrar.html', caja=caja_abierta)

@cajeros_bp.route('/historial')
@login_required
def historial():
    """Ver historial de cierres de caja"""
    page = request.args.get('page', 1, type=int)
    fecha_desde = request.args.get('fecha_desde', '')
    fecha_hasta = request.args.get('fecha_hasta', '')
    
    query = CierreCaja.query.filter_by(estado='cerrada')
    
    # Si no es admin, solo ver sus propios cierres
    if not current_user.is_gerente():
        query = query.filter_by(cajero_id=current_user.id)
    
    if fecha_desde:
        try:
            fecha_desde_dt = datetime.strptime(fecha_desde, '%Y-%m-%d')
            query = query.filter(CierreCaja.fecha_cierre >= fecha_desde_dt)
        except:
            pass
    
    if fecha_hasta:
        try:
            fecha_hasta_dt = datetime.strptime(fecha_hasta, '%Y-%m-%d') + timedelta(days=1)
            query = query.filter(CierreCaja.fecha_cierre < fecha_hasta_dt)
        except:
            pass
    
    cierres = query.order_by(CierreCaja.fecha_cierre.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    
    return render_template('caja/historial.html', 
                         cierres=cierres,
                         fecha_desde=fecha_desde,
                         fecha_hasta=fecha_hasta)

@cajeros_bp.route('/<int:id>')
@login_required
def ver_cierre(id):
    """Ver detalle de cierre de caja"""
    cierre = CierreCaja.query.get_or_404(id)
    
    # Verificar permisos
    if not current_user.is_gerente() and cierre.cajero_id != current_user.id:
        flash('No tienes permisos para ver este cierre.', 'danger')
        return redirect(url_for('cajeros.index'))
    
    return render_template('caja/ver_cierre.html', cierre=cierre)
