from extensions import db
from datetime import datetime

class Producto(db.Model):
    """Modelo de Producto"""
    __tablename__ = 'productos'
    
    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(50), unique=True, nullable=False, index=True)
    nombre = db.Column(db.String(200), nullable=False)
    descripcion = db.Column(db.Text)
    categoria = db.Column(db.String(100))
    precio_compra = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    precio_venta = db.Column(db.Numeric(10, 2), nullable=False)
    aplica_itbis = db.Column(db.Boolean, default=True, nullable=False)
    stock_minimo = db.Column(db.Integer, default=10, nullable=False)
    unidad_medida = db.Column(db.String(20), default='unidad')  # unidad, caja, libra, etc.
    activo = db.Column(db.Boolean, default=True, nullable=False)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    fecha_modificacion = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relaciones
    inventario = db.relationship('Inventario', backref='producto', uselist=False, cascade='all, delete-orphan')
    movimientos = db.relationship('MovimientoInventario', backref='producto', lazy='dynamic', cascade='all, delete-orphan')
    detalles_factura = db.relationship('DetalleFactura', backref='producto', lazy='dynamic')
    
    @property
    def stock_actual(self):
        """Obtener stock actual desde inventario"""
        if self.inventario:
            return self.inventario.cantidad
        return 0
    
    @property
    def stock_bajo(self):
        """Verificar si el stock está bajo"""
        return self.stock_actual <= self.stock_minimo
    
    @property
    def precio_con_itbis(self):
        """Calcular precio con ITBIS incluido"""
        if self.aplica_itbis:
            return float(self.precio_venta) * 1.18
        return float(self.precio_venta)
    
    @property
    def margen_beneficio(self):
        """Calcular margen de beneficio"""
        if float(self.precio_compra) > 0:
            return ((float(self.precio_venta) - float(self.precio_compra)) / float(self.precio_compra)) * 100
        return 0
    
    def __repr__(self):
        return f'<Producto {self.codigo} - {self.nombre}>'
