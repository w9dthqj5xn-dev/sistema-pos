from extensions import db
from datetime import datetime, timedelta

class CuentaCobrar(db.Model):
    """Modelo de Cuentas por Cobrar"""
    __tablename__ = 'cuentas_cobrar'
    
    id = db.Column(db.Integer, primary_key=True)
    factura_id = db.Column(db.Integer, db.ForeignKey('facturas.id'), nullable=False, unique=True)
    cliente_nombre = db.Column(db.String(200), nullable=False)
    monto_total = db.Column(db.Numeric(10, 2), nullable=False)
    monto_pagado = db.Column(db.Numeric(10, 2), default=0, nullable=False)
    saldo_pendiente = db.Column(db.Numeric(10, 2), nullable=False)
    
    fecha_emision = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    fecha_vencimiento = db.Column(db.DateTime, nullable=False)
    estado = db.Column(db.String(20), default='pendiente', nullable=False)  # pendiente, pagada, vencida, anulada
    
    # Relaciones
    pagos = db.relationship('PagoCuenta', backref='cuenta', lazy='dynamic', cascade='all, delete-orphan')
    
    @staticmethod
    def crear_desde_factura(factura, dias_plazo=30):
        """Crear cuenta por cobrar desde una factura"""
        cuenta = CuentaCobrar(
            factura_id=factura.id,
            cliente_nombre=factura.cliente_nombre,
            monto_total=factura.total,
            saldo_pendiente=factura.total,
            fecha_vencimiento=datetime.utcnow() + timedelta(days=dias_plazo)
        )
        return cuenta
    
    @property
    def esta_vencida(self):
        """Verificar si la cuenta está vencida"""
        if self.estado == 'pagada' or self.estado == 'anulada':
            return False
        return datetime.utcnow() > self.fecha_vencimiento
    
    @property
    def dias_vencidos(self):
        """Calcular días de vencimiento"""
        if not self.esta_vencida:
            return 0
        return (datetime.utcnow() - self.fecha_vencimiento).days
    
    def registrar_pago(self, monto, metodo_pago, referencia=None, observaciones=None):
        """Registrar un pago a la cuenta"""
        if float(monto) > float(self.saldo_pendiente):
            return False, "El monto excede el saldo pendiente"
        
        pago = PagoCuenta(
            cuenta_id=self.id,
            monto=monto,
            metodo_pago=metodo_pago,
            referencia=referencia,
            observaciones=observaciones
        )
        
        self.monto_pagado = float(self.monto_pagado) + float(monto)
        self.saldo_pendiente = float(self.saldo_pendiente) - float(monto)
        
        if self.saldo_pendiente <= 0:
            self.estado = 'pagada'
        
        db.session.add(pago)
        return True, "Pago registrado exitosamente"
    
    def actualizar_estado(self):
        """Actualizar estado según fecha y saldo"""
        if self.saldo_pendiente <= 0:
            self.estado = 'pagada'
        elif self.esta_vencida:
            self.estado = 'vencida'
        else:
            self.estado = 'pendiente'
    
    def __repr__(self):
        return f'<CuentaCobrar {self.cliente_nombre} - ${self.saldo_pendiente}>'


class PagoCuenta(db.Model):
    """Modelo de Pagos de Cuentas por Cobrar"""
    __tablename__ = 'pagos_cuentas'
    
    id = db.Column(db.Integer, primary_key=True)
    cuenta_id = db.Column(db.Integer, db.ForeignKey('cuentas_cobrar.id'), nullable=False)
    monto = db.Column(db.Numeric(10, 2), nullable=False)
    metodo_pago = db.Column(db.String(50), nullable=False)  # efectivo, tarjeta, transferencia, cheque
    referencia = db.Column(db.String(100))  # número de cheque, referencia de transferencia
    fecha = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    observaciones = db.Column(db.Text)
    
    def __repr__(self):
        return f'<PagoCuenta ${self.monto}>'
