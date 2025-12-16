from extensions import db
from datetime import datetime

class Inventario(db.Model):
    """Modelo de Inventario - Stock actual de productos"""
    __tablename__ = 'inventario'
    
    id = db.Column(db.Integer, primary_key=True)
    producto_id = db.Column(db.Integer, db.ForeignKey('productos.id'), nullable=False, unique=True)
    cantidad = db.Column(db.Integer, default=0, nullable=False)
    fecha_actualizacion = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def ajustar_cantidad(self, nueva_cantidad, motivo='Ajuste manual', usuario_id=None):
        """Ajustar cantidad y registrar movimiento"""
        diferencia = nueva_cantidad - self.cantidad
        self.cantidad = nueva_cantidad
        
        # Registrar movimiento
        tipo_movimiento = 'entrada' if diferencia > 0 else 'salida'
        movimiento = MovimientoInventario(
            producto_id=self.producto_id,
            tipo=tipo_movimiento,
            cantidad=abs(diferencia),
            motivo=motivo,
            usuario_id=usuario_id
        )
        db.session.add(movimiento)
    
    def __repr__(self):
        return f'<Inventario Producto:{self.producto_id} Stock:{self.cantidad}>'


class MovimientoInventario(db.Model):
    """Modelo de Movimientos de Inventario"""
    __tablename__ = 'movimientos_inventario'
    
    id = db.Column(db.Integer, primary_key=True)
    producto_id = db.Column(db.Integer, db.ForeignKey('productos.id'), nullable=False)
    tipo = db.Column(db.String(20), nullable=False)  # entrada, salida, ajuste
    cantidad = db.Column(db.Integer, nullable=False)
    motivo = db.Column(db.String(200))
    referencia = db.Column(db.String(100))  # número de factura, orden de compra, etc.
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'))
    fecha = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    observaciones = db.Column(db.Text)
    
    usuario = db.relationship('Usuario', backref='movimientos_inventario')
    
    def __repr__(self):
        return f'<MovimientoInventario {self.tipo} - {self.cantidad}>'
