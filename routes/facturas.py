from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from models.factura import Factura, DetalleFactura
from models.producto import Producto
from models.inventario import Inventario, MovimientoInventario
from models.cuenta_cobrar import CuentaCobrar
from models.cierre_caja import CierreCaja
from models.contabilidad import MovimientoContable
from extensions import db
from datetime import datetime

facturas_bp = Blueprint('facturas', __name__, url_prefix='/facturas')

@facturas_bp.route('/')
@login_required
def lista():
    """Listar facturas"""
    page = request.args.get('page', 1, type=int)
    busqueda = request.args.get('q', '')
    estado = request.args.get('estado', '')
    
    query = Factura.query
    
    if busqueda:
        query = query.filter(
            (Factura.numero.ilike(f'%{busqueda}%')) |
            (Factura.cliente_nombre.ilike(f'%{busqueda}%'))
        )
    
    if estado:
        query = query.filter_by(estado=estado)
    
    facturas = query.order_by(Factura.fecha.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    
    return render_template('facturas/lista.html', facturas=facturas, 
                         busqueda=busqueda, estado_filtro=estado)

@facturas_bp.route('/crear', methods=['GET', 'POST'])
@login_required
def crear():
    """Crear nueva factura"""
    if not current_user.puede_facturar():
        flash('No tienes permisos para crear facturas.', 'danger')
        return redirect(url_for('facturas.lista'))
    
    if request.method == 'POST':
        try:
            # Datos del cliente
            cliente_nombre = request.form.get('cliente_nombre', '').strip()
            cliente_rnc = request.form.get('cliente_rnc', '').strip()
            cliente_telefono = request.form.get('cliente_telefono', '').strip()
            cliente_direccion = request.form.get('cliente_direccion', '').strip()
            metodo_pago = request.form.get('metodo_pago', 'efectivo')
            descuento_general = float(request.form.get('descuento_general', 0))
            
            if not cliente_nombre:
                flash('El nombre del cliente es requerido.', 'danger')
                return redirect(url_for('facturas.crear'))
            
            # Crear factura
            factura = Factura(
                numero=Factura.generar_numero(),
                cliente_nombre=cliente_nombre,
                cliente_rnc=cliente_rnc,
                cliente_telefono=cliente_telefono,
                cliente_direccion=cliente_direccion,
                metodo_pago=metodo_pago,
                descuento=descuento_general,
                usuario_id=current_user.id,
                estado='pagada' if metodo_pago != 'credito' else 'pendiente'
            )
            
            # Obtener productos del formulario
            productos_ids = request.form.getlist('producto_id[]')
            cantidades = request.form.getlist('cantidad[]')
            precios = request.form.getlist('precio[]')
            descuentos = request.form.getlist('descuento[]')
            
            if not productos_ids:
                flash('Debes agregar al menos un producto.', 'danger')
                return redirect(url_for('facturas.crear'))
            
            # Procesar cada producto
            for i, prod_id in enumerate(productos_ids):
                producto = Producto.query.get(int(prod_id))
                if not producto:
                    continue
                
                cantidad = int(cantidades[i])
                precio = float(precios[i])
                descuento = float(descuentos[i]) if i < len(descuentos) else 0
                
                # Verificar stock
                if producto.stock_actual < cantidad:
                    flash(f'Stock insuficiente para {producto.nombre}. Disponible: {producto.stock_actual}', 'danger')
                    return redirect(url_for('facturas.crear'))
                
                # Crear detalle
                detalle = DetalleFactura(
                    producto_id=producto.id,
                    producto_nombre=producto.nombre,
                    cantidad=cantidad,
                    precio_unitario=precio,
                    descuento=descuento,
                    aplica_itbis=producto.aplica_itbis
                )
                detalle.calcular_totales()
                factura.detalles.append(detalle)
                
                # Actualizar inventario
                inventario = Inventario.query.filter_by(producto_id=producto.id).first()
                if inventario:
                    inventario.cantidad -= cantidad
                    
                    # Registrar movimiento
                    movimiento = MovimientoInventario(
                        producto_id=producto.id,
                        tipo='salida',
                        cantidad=cantidad,
                        motivo='Venta',
                        referencia=factura.numero,
                        usuario_id=current_user.id
                    )
                    db.session.add(movimiento)
            
            # Calcular totales de factura
            factura.calcular_totales()
            
            db.session.add(factura)
            db.session.flush()
            
            # Si es a crédito, crear cuenta por cobrar
            if metodo_pago == 'credito':
                dias_plazo = int(request.form.get('dias_plazo', 30))
                cuenta = CuentaCobrar.crear_desde_factura(factura, dias_plazo)
                db.session.add(cuenta)
            
            # Registrar en caja abierta si es efectivo, tarjeta o transferencia
            if metodo_pago in ['efectivo', 'tarjeta', 'transferencia']:
                caja_abierta = CierreCaja.query.filter_by(
                    cajero_id=current_user.id,
                    estado='abierta'
                ).first()
                
                if caja_abierta:
                    caja_abierta.registrar_venta(factura.total, metodo_pago, factura.numero)
            
            # Registrar movimientos contables
            movimientos = MovimientoContable.registrar_venta(factura, current_user.id)
            for mov in movimientos:
                db.session.add(mov)
            
            db.session.commit()
            
            flash(f'Factura {factura.numero} creada exitosamente.', 'success')
            return redirect(url_for('facturas.ver', id=factura.id))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error al crear factura: {str(e)}', 'danger')
            return redirect(url_for('facturas.crear'))
    
    # Obtener productos activos con stock
    productos = Producto.query.filter_by(activo=True).all()
    return render_template('facturas/crear.html', productos=productos)

@facturas_bp.route('/<int:id>')
@login_required
def ver(id):
    """Ver detalle de factura"""
    factura = Factura.query.get_or_404(id)
    return render_template('facturas/ver.html', factura=factura)

@facturas_bp.route('/<int:id>/anular', methods=['POST'])
@login_required
def anular(id):
    """Anular factura"""
    if not current_user.is_gerente():
        flash('No tienes permisos para anular facturas.', 'danger')
        return redirect(url_for('facturas.ver', id=id))
    
    factura = Factura.query.get_or_404(id)
    motivo = request.form.get('motivo', '').strip()
    
    if not motivo:
        flash('Debes especificar un motivo para anular la factura.', 'danger')
        return redirect(url_for('facturas.ver', id=id))
    
    exito, mensaje = factura.anular(motivo, current_user.id)
    
    if exito:
        db.session.commit()
        flash(mensaje, 'success')
    else:
        flash(mensaje, 'danger')
    
    return redirect(url_for('facturas.ver', id=id))

@facturas_bp.route('/<int:id>/imprimir')
@login_required
def imprimir(id):
    """Imprimir factura"""
    factura = Factura.query.get_or_404(id)
    return render_template('facturas/imprimir.html', factura=factura)
