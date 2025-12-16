from extensions import db
from datetime import datetime

class CierreCaja(db.Model):
    """Modelo de Cierre de Caja"""
    __tablename__ = 'cierres_caja'
    
    id = db.Column(db.Integer, primary_key=True)
    cajero_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    fecha_apertura = db.Column(db.DateTime, nullable=False)
    fecha_cierre = db.Column(db.DateTime)
    
    # Montos
    monto_inicial = db.Column(db.Numeric(10, 2), nullable=False)
    total_efectivo = db.Column(db.Numeric(10, 2), default=0)
    total_tarjeta = db.Column(db.Numeric(10, 2), default=0)
    total_transferencia = db.Column(db.Numeric(10, 2), default=0)
    total_ventas = db.Column(db.Numeric(10, 2), default=0)
    monto_esperado = db.Column(db.Numeric(10, 2), default=0)
    monto_contado = db.Column(db.Numeric(10, 2))
    diferencia = db.Column(db.Numeric(10, 2), default=0)
    
    estado = db.Column(db.String(20), default='abierta', nullable=False)  # abierta, cerrada
    observaciones = db.Column(db.Text)
    
    # Relaciones
    movimientos = db.relationship('MovimientoCaja', backref='cierre', lazy='dynamic', cascade='all, delete-orphan')
    
    @staticmethod
    def abrir_caja(cajero_id, monto_inicial):
        """Abrir una nueva caja"""
        # Verificar que no haya caja abierta
        caja_abierta = CierreCaja.query.filter_by(
            cajero_id=cajero_id,
            estado='abierta'
        ).first()
        
        if caja_abierta:
            return None, "Ya existe una caja abierta para este cajero"
        
        cierre = CierreCaja(
            cajero_id=cajero_id,
            fecha_apertura=datetime.utcnow(),
            monto_inicial=monto_inicial,
            monto_esperado=monto_inicial
        )
        
        return cierre, "Caja abierta exitosamente"
    
    def registrar_venta(self, monto, metodo_pago, referencia=None):
        """Registrar una venta en la caja"""
        movimiento = MovimientoCaja(
            cierre_id=self.id,
            tipo='venta',
            monto=monto,
            metodo_pago=metodo_pago,
            referencia=referencia,
            usuario_id=self.cajero_id
        )
        
        # Actualizar totales
        if metodo_pago == 'efectivo':
            self.total_efectivo = float(self.total_efectivo) + float(monto)
        elif metodo_pago == 'tarjeta':
            self.total_tarjeta = float(self.total_tarjeta) + float(monto)
        elif metodo_pago == 'transferencia':
            self.total_transferencia = float(self.total_transferencia) + float(monto)
        
        self.total_ventas = float(self.total_ventas) + float(monto)
        self.monto_esperado = float(self.monto_inicial) + float(self.total_efectivo)
        
        db.session.add(movimiento)
        return movimiento
    
    def cerrar_caja(self, monto_contado, observaciones=None):
        """Cerrar la caja"""
        if self.estado == 'cerrada':
            return False, "La caja ya está cerrada"
        
        self.fecha_cierre = datetime.utcnow()
        self.monto_contado = monto_contado
        self.diferencia = float(monto_contado) - float(self.monto_esperado)
        self.estado = 'cerrada'
        self.observaciones = observaciones
        
        return True, "Caja cerrada exitosamente"
    
    @property
    def total_transacciones(self):
        """Total de transacciones"""
        return self.movimientos.count()
    
    def __repr__(self):
        return f'<CierreCaja {self.fecha_apertura}>'


class MovimientoCaja(db.Model):
    """Modelo de Movimientos de Caja"""
    __tablename__ = 'movimientos_caja'
    
    id = db.Column(db.Integer, primary_key=True)
    cierre_id = db.Column(db.Integer, db.ForeignKey('cierres_caja.id'), nullable=False)
    tipo = db.Column(db.String(20), nullable=False)  # venta, retiro, ingreso
    monto = db.Column(db.Numeric(10, 2), nullable=False)
    metodo_pago = db.Column(db.String(50))  # efectivo, tarjeta, transferencia
    referencia = db.Column(db.String(100))  # número de factura, etc.
    descripcion = db.Column(db.String(200))
    fecha = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'))
    
    def __repr__(self):
        return f'<MovimientoCaja {self.tipo} - ${self.monto}>'
