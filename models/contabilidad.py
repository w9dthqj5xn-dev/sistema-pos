from extensions import db
from datetime import datetime

class CategoriaContable(db.Model):
    """Modelo de Categorías Contables"""
    __tablename__ = 'categorias_contables'
    
    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(20), unique=True, nullable=False)
    nombre = db.Column(db.String(100), nullable=False)
    tipo = db.Column(db.String(20), nullable=False)  # activo, pasivo, ingreso, gasto, capital
    descripcion = db.Column(db.Text)
    activa = db.Column(db.Boolean, default=True)
    
    # Relaciones
    movimientos = db.relationship('MovimientoContable', backref='categoria', lazy='dynamic')
    
    def __repr__(self):
        return f'<CategoriaContable {self.codigo} - {self.nombre}>'


class MovimientoContable(db.Model):
    """Modelo de Movimientos Contables"""
    __tablename__ = 'movimientos_contables'
    
    id = db.Column(db.Integer, primary_key=True)
    fecha = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    categoria_id = db.Column(db.Integer, db.ForeignKey('categorias_contables.id'), nullable=False)
    tipo_movimiento = db.Column(db.String(20), nullable=False)  # debito, credito
    monto = db.Column(db.Numeric(10, 2), nullable=False)
    descripcion = db.Column(db.String(300), nullable=False)
    referencia = db.Column(db.String(100))  # factura, pago, etc.
    origen = db.Column(db.String(50))  # venta, compra, pago, ajuste
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'))
    
    usuario = db.relationship('Usuario', backref='movimientos_contables')
    
    @staticmethod
    def registrar_venta(factura, usuario_id):
        """Registrar movimientos contables de una venta"""
        movimientos = []
        
        # Débito: Efectivo/Cuentas por cobrar
        if factura.metodo_pago == 'credito':
            categoria = CategoriaContable.query.filter_by(codigo='1.2').first()  # Cuentas por cobrar
            descripcion = f'Venta a crédito - Factura {factura.numero}'
        else:
            categoria = CategoriaContable.query.filter_by(codigo='1.1').first()  # Efectivo
            descripcion = f'Venta en {factura.metodo_pago} - Factura {factura.numero}'
        
        if categoria:
            mov_debito = MovimientoContable(
                categoria_id=categoria.id,
                tipo_movimiento='debito',
                monto=factura.total,
                descripcion=descripcion,
                referencia=factura.numero,
                origen='venta',
                usuario_id=usuario_id
            )
            movimientos.append(mov_debito)
        
        # Crédito: Ingresos por ventas
        categoria_ingreso = CategoriaContable.query.filter_by(codigo='4.1').first()
        if categoria_ingreso:
            mov_credito = MovimientoContable(
                categoria_id=categoria_ingreso.id,
                tipo_movimiento='credito',
                monto=factura.total,
                descripcion=f'Ingreso por venta - Factura {factura.numero}',
                referencia=factura.numero,
                origen='venta',
                usuario_id=usuario_id
            )
            movimientos.append(mov_credito)
        
        return movimientos
    
    @staticmethod
    def registrar_pago_cuenta(pago, usuario_id):
        """Registrar movimiento contable de pago de cuenta por cobrar"""
        movimientos = []
        
        # Débito: Efectivo
        categoria_efectivo = CategoriaContable.query.filter_by(codigo='1.1').first()
        if categoria_efectivo:
            mov_debito = MovimientoContable(
                categoria_id=categoria_efectivo.id,
                tipo_movimiento='debito',
                monto=pago.monto,
                descripcion=f'Pago recibido - {pago.metodo_pago}',
                referencia=pago.referencia,
                origen='pago',
                usuario_id=usuario_id
            )
            movimientos.append(mov_debito)
        
        # Crédito: Cuentas por cobrar
        categoria_cxc = CategoriaContable.query.filter_by(codigo='1.2').first()
        if categoria_cxc:
            mov_credito = MovimientoContable(
                categoria_id=categoria_cxc.id,
                tipo_movimiento='credito',
                monto=pago.monto,
                descripcion=f'Reducción de cuenta por cobrar',
                referencia=pago.referencia,
                origen='pago',
                usuario_id=usuario_id
            )
            movimientos.append(mov_credito)
        
        return movimientos
    
    def __repr__(self):
        return f'<MovimientoContable {self.tipo_movimiento} - ${self.monto}>'
