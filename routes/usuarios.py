from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models.usuario import Usuario
from extensions import db

usuarios_bp = Blueprint('usuarios', __name__, url_prefix='/usuarios')

@usuarios_bp.route('/')
@login_required
def lista():
    if current_user.rol != 'admin':
        flash('Solo los administradores pueden gestionar usuarios', 'error')
        return redirect(url_for('facturas.lista'))
    
    usuarios = Usuario.query.all()
    return render_template('usuarios/lista.html', usuarios=usuarios)

@usuarios_bp.route('/crear', methods=['GET', 'POST'])
@login_required
def crear():
    if current_user.rol != 'admin':
        flash('Solo los administradores pueden crear usuarios', 'error')
        return redirect(url_for('facturas.lista'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        nombre_completo = request.form.get('nombre_completo')
        password = request.form.get('password')
        rol = request.form.get('rol')
        
        # Verificar si el usuario ya existe
        if Usuario.query.filter_by(username=username).first():
            flash('Ya existe un usuario con ese nombre de usuario', 'error')
            return render_template('usuarios/crear.html')
        
        if Usuario.query.filter_by(email=email).first():
            flash('Ya existe un usuario con ese email', 'error')
            return render_template('usuarios/crear.html')
        
        usuario = Usuario(
            username=username,
            email=email,
            nombre_completo=nombre_completo,
            rol=rol,
            activo=True
        )
        usuario.set_password(password)
        
        db.session.add(usuario)
        db.session.commit()
        
        flash(f'Usuario {username} creado exitosamente', 'success')
        return redirect(url_for('usuarios.lista'))
    
    return render_template('usuarios/crear.html')

@usuarios_bp.route('/<int:id>/editar', methods=['GET', 'POST'])
@login_required
def editar(id):
    if current_user.rol != 'admin':
        flash('Solo los administradores pueden editar usuarios', 'error')
        return redirect(url_for('facturas.lista'))
    
    usuario = Usuario.query.get_or_404(id)
    
    if request.method == 'POST':
        usuario.email = request.form.get('email')
        usuario.nombre_completo = request.form.get('nombre_completo')
        usuario.rol = request.form.get('rol')
        usuario.activo = request.form.get('activo') == 'on'
        
        # Solo cambiar contraseña si se proporciona una nueva
        nueva_password = request.form.get('password')
        if nueva_password:
            usuario.set_password(nueva_password)
        
        db.session.commit()
        
        flash('Usuario actualizado exitosamente', 'success')
        return redirect(url_for('usuarios.lista'))
    
    return render_template('usuarios/editar.html', usuario=usuario)

@usuarios_bp.route('/<int:id>/eliminar', methods=['POST'])
@login_required
def eliminar(id):
    if current_user.rol != 'admin':
        flash('Solo los administradores pueden eliminar usuarios', 'error')
        return redirect(url_for('facturas.lista'))
    
    usuario = Usuario.query.get_or_404(id)
    
    if usuario.id == current_user.id:
        flash('No puedes eliminar tu propio usuario', 'error')
        return redirect(url_for('usuarios.lista'))
    
    usuario.activo = False
    db.session.commit()
    
    flash('Usuario desactivado exitosamente', 'success')
    return redirect(url_for('usuarios.lista'))
