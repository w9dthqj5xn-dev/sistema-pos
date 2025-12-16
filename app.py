from flask import Flask, redirect, url_for
from extensions import db, login_manager
from config import Config
import os

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    
    # Ruta raíz
    @app.route('/')
    def index():
        return redirect(url_for('auth.login'))
    
    # Registrar blueprints
    from routes.auth import auth_bp
    from routes.productos import productos_bp
    from routes.facturas import facturas_bp
    from routes.inventario import inventario_bp
    from routes.cuentas_cobrar import cuentas_cobrar_bp
    from routes.cajeros import cajeros_bp
    from routes.reportes import reportes_bp
    from routes.contabilidad import contabilidad_bp
    from routes.usuarios import usuarios_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(productos_bp)
    app.register_blueprint(facturas_bp)
    app.register_blueprint(inventario_bp)
    app.register_blueprint(cuentas_cobrar_bp)
    app.register_blueprint(cajeros_bp)
    app.register_blueprint(reportes_bp)
    app.register_blueprint(contabilidad_bp)
    app.register_blueprint(usuarios_bp)
    
    # Crear tablas si no existen
    with app.app_context():
        db.create_all()
        # Crear usuarios por defecto si no existen
        from models.usuario import Usuario
        
        # Admin
        admin = Usuario.query.filter_by(username='admin').first()
        if not admin:
            admin = Usuario(
                username='admin',
                email='admin@pos.com',
                nombre_completo='Administrador del Sistema',
                rol='admin',
                activo=True
            )
            admin.set_password('admin123')
            db.session.add(admin)
        
        # Gerente
        gerente = Usuario.query.filter_by(username='gerente').first()
        if not gerente:
            gerente = Usuario(
                username='gerente',
                email='gerente@pos.com',
                nombre_completo='Gerente de Tienda',
                rol='gerente',
                activo=True
            )
            gerente.set_password('gerente123')
            db.session.add(gerente)
        
        # Cajero
        cajero = Usuario.query.filter_by(username='cajero').first()
        if not cajero:
            cajero = Usuario(
                username='cajero',
                email='cajero@pos.com',
                nombre_completo='Cajero Principal',
                rol='cajero',
                activo=True
            )
            cajero.set_password('cajero123')
            db.session.add(cajero)
        
        db.session.commit()
    
    return app

if __name__ == '__main__':
    app = create_app()
    port = int(os.environ.get('PORT', 5001))
    print(f"""
    ╔══════════════════════════════════════════════╗
    ║       Sistema POS - Punto de Venta          ║
    ║                                              ║
    ║  Servidor iniciado en: http://localhost:{port} ║
    ║                                              ║
    ║  Usuario por defecto:                        ║
    ║    Username: admin                           ║
    ║    Password: admin123                        ║
    ║                                              ║
    ║  ⚠️  Cambia la contraseña en producción     ║
    ╚══════════════════════════════════════════════╝
    """)
    app.run(debug=True, host='0.0.0.0', port=port)

# Punto de entrada para Gunicorn
app = create_app()
