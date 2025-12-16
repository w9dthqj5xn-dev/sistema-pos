from extensions import db
from datetime import datetime

class Factura(db.Model):
    """Modelo de Factura"""
    __tablename__ = 'facturas'
    
    id = db.Column(db.Integer, primary_key=True)
    numero = db.Column(db.String(50), unique=True, nullable=False, index=True)
    cliente_nombre = db.Column(db.String(200), nullable=False)
    cliente_rnc = db.Column(db.String(20))
    cliente_telefono = db.Column(db.String(20))
    cliente_direccion = db.Column(db.String(300))
    
    subtotal = db.Column(db.Numeric(10, 2), nullable=False)
    descuento = db.Column(db.Numeric(10, 2), default=0)
    itbis = db.Column(db.Numeric(10, 2), default=0)
    total = db.Column(db.Numeric(10, 2), nullable=False)
    
    metodo_pago = db.Column(db.String(50), nullable=False)  # efectivo, tarjeta, transferencia, credito
    estado = db.Column(db.String(20), default='pagada', nullable=False)  # pagada, pendiente, anulada
    
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    fecha = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    fecha_anulacion = db.Column(db.DateTime)
    motivo_anulacion = db.Column(db.String(200))
    
    # Relaciones
    detalles = db.relationship('DetalleFactura', backref='factura', lazy='dynamic', cascade='all, delete-orphan')
    cuenta_cobrar = db.relationship('CuentaCobrar', backref='factura', uselist=False, cascade='all, delete-orphan')
    
    @staticmethod
    def generar_numero():
        """Generar número de factura secuencial"""
        ultima = Factura.query.order_by(Factura.id.desc()).first()
        if ultima:
            try:
                ultimo_num = int(ultima.numero.split('-')[1])
                return f'FAC-{ultimo_num + 1:08d}'
            except:
                pass
        return 'FAC-00000001'
    
    def calcular_totales(self):
        """Calcular totales de la factura"""
        self.subtotal = sum(float(d.subtotal) for d in self.detalles)
        self.itbis = sum(float(d.itbis) for d in self.detalles)
        self.total = float(self.subtotal) + float(self.itbis) - float(self.descuento)
    
    def anular(self, motivo, usuario_id):
        """Anular factura y devolver stock"""
        if self.estado == 'anulada':
            return False, "La factura ya está anulada"
        
        # Devolver productos al inventario
        from models.inventario import Inventario, MovimientoInventario
        for detalle in self.detalles:
            inventario = Inventario.query.filter_by(producto_id=detalle.producto_id).first()
            if inventario:
                inventario.cantidad += detalle.cantidad
                
                # Registrar movimiento
                movimiento = MovimientoInventario(
                    producto_id=detalle.producto_id,
                    tipo='entrada',
                    cantidad=detalle.cantidad,
                    motivo='Anulación de factura',
                    referencia=self.numero,
                    usuario_id=usuario_id
                )
                db.session.add(movimiento)
        
        self.estado = 'anulada'
        self.fecha_anulacion = datetime.utcnow()
        self.motivo_anulacion = motivo
        
        # Si tiene cuenta por cobrar, marcarla como anulada
        if self.cuenta_cobrar:
            self.cuenta_cobrar.estado = 'anulada'
        
        return True, "Factura anulada exitosamente"
    
    def __repr__(self):
        return f'<Factura {self.numero}>'


class DetalleFactura(db.Model):
    """Modelo de Detalle de Factura"""
    __tablename__ = 'detalles_factura'
    
    id = db.Column(db.Integer, primary_key=True)
    factura_id = db.Column(db.Integer, db.ForeignKey('facturas.id'), nullable=False)
    producto_id = db.Column(db.Integer, db.ForeignKey('productos.id'), nullable=False)
    
    producto_nombre = db.Column(db.String(200), nullable=False)
    cantidad = db.Column(db.Integer, nullable=False)
    precio_unitario = db.Column(db.Numeric(10, 2), nullable=False)
    descuento = db.Column(db.Numeric(10, 2), default=0)
    subtotal = db.Column(db.Numeric(10, 2), nullable=False)
    aplica_itbis = db.Column(db.Boolean, default=True)
    itbis = db.Column(db.Numeric(10, 2), default=0)
    total = db.Column(db.Numeric(10, 2), nullable=False)
    
    def calcular_totales(self):
        """Calcular totales del detalle"""
        subtotal = (float(self.precio_unitario) * self.cantidad) - float(self.descuento)
        self.subtotal = subtotal
        
        if self.aplica_itbis:
            self.itbis = subtotal * 0.18
        else:
            self.itbis = 0
        
        self.total = subtotal + float(self.itbis)
    
    def __repr__(self):
        return f'<DetalleFactura {self.producto_nombre} x{self.cantidad}>'
