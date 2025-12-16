from extensions import db
from datetime import datetime
import hashlib
import secrets

class Licencia(db.Model):
    """Modelo de Licencia del Sistema"""
    __tablename__ = 'licencias'
    
    id = db.Column(db.Integer, primary_key=True)
    codigo_licencia = db.Column(db.String(100), unique=True, nullable=False)
    nombre_empresa = db.Column(db.String(200), nullable=False)
    rnc_empresa = db.Column(db.String(20))
    email_contacto = db.Column(db.String(120))
    telefono_contacto = db.Column(db.String(20))
    
    fecha_activacion = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    fecha_expiracion = db.Column(db.DateTime)  # None = sin expiración (licencia perpetua)
    activa = db.Column(db.Boolean, default=True, nullable=False)
    tipo_licencia = db.Column(db.String(20), default='perpetua')  # perpetua, anual, mensual
    
    max_usuarios = db.Column(db.Integer, default=10)
    max_productos = db.Column(db.Integer)  # None = ilimitado
    
    observaciones = db.Column(db.Text)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    
    @staticmethod
    def generar_codigo_licencia(nombre_empresa, master_key='MASTER-KEY-2025'):
        """Generar código de licencia único"""
        timestamp = str(datetime.utcnow().timestamp())
        data = f"{nombre_empresa}{timestamp}{master_key}"
        hash_obj = hashlib.sha256(data.encode())
        codigo = hash_obj.hexdigest()[:25].upper()
        
        # Formatear como XXXXX-XXXXX-XXXXX-XXXXX-XXXXX
        return '-'.join([codigo[i:i+5] for i in range(0, 25, 5)])
    
    @staticmethod
    def validar_codigo(codigo):
        """Validar formato de código de licencia"""
        # Verificar formato XXXXX-XXXXX-XXXXX-XXXXX-XXXXX
        if not codigo or len(codigo) != 29:
            return False
        
        partes = codigo.split('-')
        if len(partes) != 5:
            return False
        
        for parte in partes:
            if len(parte) != 5:
                return False
        
        return True
    
    @staticmethod
    def activar_licencia(codigo, nombre_empresa, rnc=None, email=None, telefono=None):
        """Activar una nueva licencia"""
        # Validar formato
        if not Licencia.validar_codigo(codigo):
            return None, "Formato de código de licencia inválido"
        
        # Verificar que no exista
        existe = Licencia.query.filter_by(codigo_licencia=codigo).first()
        if existe:
            if existe.activa:
                return None, "Esta licencia ya está activada"
            else:
                return None, "Esta licencia ha sido desactivada"
        
        # Crear nueva licencia
        licencia = Licencia(
            codigo_licencia=codigo,
            nombre_empresa=nombre_empresa,
            rnc_empresa=rnc,
            email_contacto=email,
            telefono_contacto=telefono,
            tipo_licencia='perpetua',
            activa=True
        )
        
        db.session.add(licencia)
        db.session.commit()
        
        return licencia, "Licencia activada exitosamente"
    
    @property
    def esta_activa(self):
        """Verificar si la licencia está activa"""
        if not self.activa:
            return False
        
        # Verificar expiración si aplica
        if self.fecha_expiracion:
            return datetime.utcnow() < self.fecha_expiracion
        
        return True
    
    @property
    def dias_restantes(self):
        """Días restantes de la licencia"""
        if not self.fecha_expiracion:
            return None  # Licencia perpetua
        
        if self.esta_activa:
            delta = self.fecha_expiracion - datetime.utcnow()
            return delta.days
        
        return 0
    
    @staticmethod
    def obtener_licencia_activa():
        """Obtener la licencia activa del sistema"""
        return Licencia.query.filter_by(activa=True).first()
    
    @staticmethod
    def sistema_licenciado():
        """Verificar si el sistema tiene una licencia activa"""
        licencia = Licencia.obtener_licencia_activa()
        return licencia is not None and licencia.esta_activa
    
    def __repr__(self):
        return f'<Licencia {self.nombre_empresa}>'
