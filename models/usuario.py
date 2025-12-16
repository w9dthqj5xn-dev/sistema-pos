from extensions import db, login_manager
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

class Usuario(UserMixin, db.Model):
    """Modelo de Usuario con autenticación"""
    __tablename__ = 'usuarios'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    nombre_completo = db.Column(db.String(200), nullable=False)
    rol = db.Column(db.String(20), nullable=False, default='cajero')  # admin, gerente, cajero
    activo = db.Column(db.Boolean, default=True, nullable=False)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    ultimo_acceso = db.Column(db.DateTime)
    
    # Relaciones
    facturas = db.relationship('Factura', backref='usuario', lazy='dynamic')
    movimientos_caja = db.relationship('MovimientoCaja', backref='usuario', lazy='dynamic')
    cierres_caja = db.relationship('CierreCaja', backref='cajero', lazy='dynamic')
    
    def set_password(self, password):
        """Establecer contraseña hasheada"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verificar contraseña"""
        return check_password_hash(self.password_hash, password)
    
    def is_admin(self):
        """Verificar si es administrador"""
        return self.rol == 'admin'
    
    def is_gerente(self):
        """Verificar si es gerente o admin"""
        return self.rol in ['admin', 'gerente']
    
    def puede_facturar(self):
        """Verificar si puede crear facturas"""
        return self.rol in ['admin', 'gerente', 'cajero']
    
    def actualizar_ultimo_acceso(self):
        """Actualizar fecha de último acceso"""
        self.ultimo_acceso = datetime.utcnow()
        db.session.commit()
    
    def __repr__(self):
        return f'<Usuario {self.username}>'

@login_manager.user_loader
def load_user(user_id):
    return Usuario.query.get(int(user_id))
