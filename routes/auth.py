from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from models.usuario import Usuario
from models.licencia import Licencia
from extensions import db

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Página de inicio de sesión"""
    if current_user.is_authenticated:
        return redirect(url_for('facturas.lista'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        remember = request.form.get('remember', False)
        
        usuario = Usuario.query.filter_by(username=username).first()
        
        if usuario and usuario.check_password(password):
            if not usuario.activo:
                flash('Tu cuenta está desactivada. Contacta al administrador.', 'danger')
                return redirect(url_for('auth.login'))
            
            login_user(usuario, remember=remember)
            usuario.actualizar_ultimo_acceso()
            
            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            return redirect(url_for('facturas.lista'))
        else:
            flash('Usuario o contraseña incorrectos.', 'danger')
    
    return render_template('auth/login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    """Cerrar sesión"""
    logout_user()
    flash('Sesión cerrada exitosamente.', 'success')
    return redirect(url_for('auth.login'))

@auth_bp.route('/activar-licencia', methods=['GET', 'POST'])
@login_required
def activar_licencia():
    """Activar licencia del sistema"""
    if not current_user.is_admin():
        flash('No tienes permisos para acceder a esta sección.', 'danger')
        return redirect(url_for('facturas.lista'))
    
    licencia_actual = Licencia.obtener_licencia_activa()
    
    if request.method == 'POST':
        codigo = request.form.get('codigo_licencia', '').strip()
        nombre_empresa = request.form.get('nombre_empresa', '').strip()
        rnc = request.form.get('rnc', '').strip()
        email = request.form.get('email', '').strip()
        telefono = request.form.get('telefono', '').strip()
        
        if not codigo or not nombre_empresa:
            flash('Código de licencia y nombre de empresa son requeridos.', 'danger')
            return redirect(url_for('auth.activar_licencia'))
        
        licencia, mensaje = Licencia.activar_licencia(
            codigo=codigo,
            nombre_empresa=nombre_empresa,
            rnc=rnc,
            email=email,
            telefono=telefono
        )
        
        if licencia:
            flash(mensaje, 'success')
            return redirect(url_for('auth.activar_licencia'))
        else:
            flash(mensaje, 'danger')
    
    return render_template('auth/activar_licencia.html', licencia=licencia_actual)

@auth_bp.route('/perfil')
@login_required
def perfil():
    """Ver perfil del usuario"""
    return render_template('auth/perfil.html')

@auth_bp.route('/cambiar-password', methods=['POST'])
@login_required
def cambiar_password():
    """Cambiar contraseña del usuario"""
    password_actual = request.form.get('password_actual')
    password_nueva = request.form.get('password_nueva')
    password_confirmacion = request.form.get('password_confirmacion')
    
    if not current_user.check_password(password_actual):
        flash('La contraseña actual es incorrecta.', 'danger')
        return redirect(url_for('auth.perfil'))
    
    if password_nueva != password_confirmacion:
        flash('Las contraseñas nuevas no coinciden.', 'danger')
        return redirect(url_for('auth.perfil'))
    
    if len(password_nueva) < 6:
        flash('La contraseña debe tener al menos 6 caracteres.', 'danger')
        return redirect(url_for('auth.perfil'))
    
    current_user.set_password(password_nueva)
    db.session.commit()
    
    flash('Contraseña actualizada exitosamente.', 'success')
    return redirect(url_for('auth.perfil'))
