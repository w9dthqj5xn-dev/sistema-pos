#!/usr/bin/env python3
"""
Script para generar todos los templates HTML faltantes del sistema POS
"""

import os

# Directorio base de templates
BASE_DIR = "templates"

# Templates a crear con su contenido
TEMPLATES = {
    # Facturas
    "facturas/lista.html": '''{% extends "base.html" %}
{% block title %}Facturas - Sistema POS{% endblock %}
{% block content %}
<div class="page-header d-flex justify-content-between align-items-center">
    <h1><i class="bi bi-receipt"></i> Facturas</h1>
    <a href="{{ url_for('facturas.crear') }}" class="btn btn-primary">
        <i class="bi bi-plus-circle"></i> Nueva Factura
    </a>
</div>

<div class="card mb-3">
    <div class="card-body">
        <form method="GET" class="row g-3">
            <div class="col-md-5">
                <input type="text" name="q" class="form-control" placeholder="Buscar..." value="{{ busqueda }}">
            </div>
            <div class="col-md-4">
                <select name="estado" class="form-select">
                    <option value="">Todos los estados</option>
                    <option value="pagada" {% if estado_filtro == 'pagada' %}selected{% endif %}>Pagada</option>
                    <option value="pendiente" {% if estado_filtro == 'pendiente' %}selected{% endif %}>Pendiente</option>
                    <option value="anulada" {% if estado_filtro == 'anulada' %}selected{% endif %}>Anulada</option>
                </select>
            </div>
            <div class="col-md-3">
                <button type="submit" class="btn btn-primary"><i class="bi bi-search"></i> Buscar</button>
            </div>
        </form>
    </div>
</div>

<div class="card">
    <div class="card-body">
        <div class="table-responsive">
            <table class="table table-hover">
                <thead>
                    <tr>
                        <th>Número</th>
                        <th>Cliente</th>
                        <th>Fecha</th>
                        <th>Total</th>
                        <th>Método Pago</th>
                        <th>Estado</th>
                        <th>Acciones</th>
                    </tr>
                </thead>
                <tbody>
                    {% for factura in facturas.items %}
                    <tr>
                        <td><strong>{{ factura.numero }}</strong></td>
                        <td>{{ factura.cliente_nombre }}</td>
                        <td>{{ factura.fecha.strftime('%d/%m/%Y %H:%M') }}</td>
                        <td>RD$ {{ "%.2f"|format(factura.total) }}</td>
                        <td><span class="badge bg-info">{{ factura.metodo_pago }}</span></td>
                        <td>
                            {% if factura.estado == 'pagada' %}
                            <span class="badge bg-success">Pagada</span>
                            {% elif factura.estado == 'pendiente' %}
                            <span class="badge bg-warning">Pendiente</span>
                            {% else %}
                            <span class="badge bg-danger">Anulada</span>
                            {% endif %}
                        </td>
                        <td>
                            <a href="{{ url_for('facturas.ver', id=factura.id) }}" class="btn btn-sm btn-outline-primary">
                                <i class="bi bi-eye"></i>
                            </a>
                        </td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
    </div>
</div>
{% endblock %}''',

    "facturas/crear.html": '''{% extends "base.html" %}
{% block title %}Nueva Factura - Sistema POS{% endblock %}
{% block content %}
<div class="page-header">
    <h1><i class="bi bi-plus-circle"></i> Nueva Factura</h1>
</div>

<form method="POST" id="formFactura">
    <div class="row">
        <div class="col-md-8">
            <div class="card mb-3">
                <div class="card-header">Datos del Cliente</div>
                <div class="card-body">
                    <div class="row">
                        <div class="col-md-6 mb-3">
                            <label for="cliente_nombre" class="form-label">Nombre *</label>
                            <input type="text" class="form-control" id="cliente_nombre" name="cliente_nombre" required>
                        </div>
                        <div class="col-md-6 mb-3">
                            <label for="cliente_telefono" class="form-label">Teléfono</label>
                            <input type="text" class="form-control" id="cliente_telefono" name="cliente_telefono">
                        </div>
                    </div>
                </div>
            </div>

            <div class="card">
                <div class="card-header">Productos</div>
                <div class="card-body">
                    <div id="productos-lista"></div>
                    <button type="button" class="btn btn-outline-primary" onclick="agregarProducto()">
                        <i class="bi bi-plus"></i> Agregar Producto
                    </button>
                </div>
            </div>
        </div>

        <div class="col-md-4">
            <div class="card">
                <div class="card-header">Resumen</div>
                <div class="card-body">
                    <p><strong>Subtotal:</strong> <span id="subtotal">RD$ 0.00</span></p>
                    <p><strong>ITBIS:</strong> <span id="itbis">RD$ 0.00</span></p>
                    <p><strong>Total:</strong> <span id="total" class="h4">RD$ 0.00</span></p>
                    
                    <hr>
                    
                    <div class="mb-3">
                        <label for="metodo_pago" class="form-label">Método de Pago</label>
                        <select class="form-select" id="metodo_pago" name="metodo_pago" required>
                            <option value="efectivo">Efectivo</option>
                            <option value="tarjeta">Tarjeta</option>
                            <option value="transferencia">Transferencia</option>
                            <option value="credito">Crédito</option>
                        </select>
                    </div>

                    <button type="submit" class="btn btn-primary w-100">
                        <i class="bi bi-check-circle"></i> Crear Factura
                    </button>
                </div>
            </div>
        </div>
    </div>
</form>
{% endblock %}''',

    "facturas/ver.html": '''{% extends "base.html" %}
{% block title %}Factura {{ factura.numero }} - Sistema POS{% endblock %}
{% block content %}
<div class="page-header d-flex justify-content-between">
    <h1><i class="bi bi-receipt"></i> Factura {{ factura.numero }}</h1>
    <div>
        <a href="{{ url_for('facturas.imprimir', id=factura.id) }}" class="btn btn-outline-primary" target="_blank">
            <i class="bi bi-printer"></i> Imprimir
        </a>
        {% if factura.estado != 'anulada' and current_user.is_gerente() %}
        <button class="btn btn-outline-danger" data-bs-toggle="modal" data-bs-target="#modalAnular">
            <i class="bi bi-x-circle"></i> Anular
        </button>
        {% endif %}
    </div>
</div>

<div class="row">
    <div class="col-md-8">
        <div class="card">
            <div class="card-body">
                <h5>Datos del Cliente</h5>
                <p><strong>Nombre:</strong> {{ factura.cliente_nombre }}</p>
                <p><strong>Fecha:</strong> {{ factura.fecha.strftime('%d/%m/%Y %H:%M') }}</p>
                
                <hr>
                
                <h5>Productos</h5>
                <table class="table">
                    <thead>
                        <tr>
                            <th>Producto</th>
                            <th>Cantidad</th>
                            <th>Precio</th>
                            <th>Total</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for detalle in factura.detalles %}
                        <tr>
                            <td>{{ detalle.producto_nombre }}</td>
                            <td>{{ detalle.cantidad }}</td>
                            <td>RD$ {{ "%.2f"|format(detalle.precio_unitario) }}</td>
                            <td>RD$ {{ "%.2f"|format(detalle.total) }}</td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
    </div>

    <div class="col-md-4">
        <div class="card">
            <div class="card-body">
                <h5>Totales</h5>
                <p><strong>Subtotal:</strong> RD$ {{ "%.2f"|format(factura.subtotal) }}</p>
                <p><strong>ITBIS:</strong> RD$ {{ "%.2f"|format(factura.itbis) }}</p>
                <p class="h4"><strong>Total:</strong> RD$ {{ "%.2f"|format(factura.total) }}</p>
                <p><strong>Estado:</strong> 
                    {% if factura.estado == 'pagada' %}
                    <span class="badge bg-success">Pagada</span>
                    {% elif factura.estado == 'pendiente' %}
                    <span class="badge bg-warning">Pendiente</span>
                    {% else %}
                    <span class="badge bg-danger">Anulada</span>
                    {% endif %}
                </p>
            </div>
        </div>
    </div>
</div>
{% endblock %}''',

    # Inventario
    "inventario/lista.html": '''{% extends "base.html" %}
{% block title %}Inventario - Sistema POS{% endblock %}
{% block content %}
<div class="page-header">
    <h1><i class="bi bi-box"></i> Inventario</h1>
</div>

<div class="card">
    <div class="card-body">
        <div class="table-responsive">
            <table class="table table-hover">
                <thead>
                    <tr>
                        <th>Código</th>
                        <th>Producto</th>
                        <th>Stock Actual</th>
                        <th>Stock Mínimo</th>
                        <th>Estado</th>
                        <th>Acciones</th>
                    </tr>
                </thead>
                <tbody>
                    {% for producto, inv in inventario.items %}
                    <tr>
                        <td><code>{{ producto.codigo }}</code></td>
                        <td>{{ producto.nombre }}</td>
                        <td>{{ inv.cantidad }}</td>
                        <td>{{ producto.stock_minimo }}</td>
                        <td>
                            {% if inv.cantidad == 0 %}
                            <span class="badge bg-danger">Sin Stock</span>
                            {% elif inv.cantidad <= producto.stock_minimo %}
                            <span class="badge bg-warning">Stock Bajo</span>
                            {% else %}
                            <span class="badge bg-success">Normal</span>
                            {% endif %}
                        </td>
                        <td>
                            <a href="{{ url_for('inventario.ajustar', producto_id=producto.id) }}" 
                               class="btn btn-sm btn-outline-primary">
                                <i class="bi bi-pencil"></i> Ajustar
                            </a>
                        </td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
    </div>
</div>
{% endblock %}''',

    "inventario/ajustar.html": '''{% extends "base.html" %}
{% block title %}Ajustar Inventario - Sistema POS{% endblock %}
{% block content %}
<div class="page-header">
    <h1><i class="bi bi-pencil"></i> Ajustar Inventario: {{ producto.nombre }}</h1>
</div>

<div class="row">
    <div class="col-md-6">
        <div class="card">
            <div class="card-body">
                <form method="POST">
                    <div class="mb-3">
                        <label class="form-label">Stock Actual</label>
                        <input type="text" class="form-control" value="{{ inventario.cantidad }}" disabled>
                    </div>

                    <div class="mb-3">
                        <label for="nueva_cantidad" class="form-label">Nueva Cantidad *</label>
                        <input type="number" class="form-control" id="nueva_cantidad" name="nueva_cantidad" 
                               value="{{ inventario.cantidad }}" min="0" required>
                    </div>

                    <div class="mb-3">
                        <label for="motivo" class="form-label">Motivo *</label>
                        <select class="form-select" id="motivo" name="motivo" required>
                            <option value="Ajuste de inventario">Ajuste de inventario</option>
                            <option value="Corrección de error">Corrección de error</option>
                            <option value="Daño o pérdida">Daño o pérdida</option>
                            <option value="Devolución">Devolución</option>
                            <option value="Otro">Otro</option>
                        </select>
                    </div>

                    <div class="mb-3">
                        <label for="observaciones" class="form-label">Observaciones</label>
                        <textarea class="form-control" id="observaciones" name="observaciones" rows="3"></textarea>
                    </div>

                    <button type="submit" class="btn btn-primary">
                        <i class="bi bi-check-circle"></i> Guardar Ajuste
                    </button>
                    <a href="{{ url_for('inventario.lista') }}" class="btn btn-secondary">Cancelar</a>
                </form>
            </div>
        </div>
    </div>
</div>
{% endblock %}''',

    "inventario/movimientos.html": '''{% extends "base.html" %}
{% block title %}Movimientos de Inventario - Sistema POS{% endblock %}
{% block content %}
<div class="page-header">
    <h1><i class="bi bi-arrow-left-right"></i> Movimientos de Inventario</h1>
</div>

<div class="card">
    <div class="card-body">
        <div class="table-responsive">
            <table class="table table-hover">
                <thead>
                    <tr>
                        <th>Fecha</th>
                        <th>Producto</th>
                        <th>Tipo</th>
                        <th>Cantidad</th>
                        <th>Motivo</th>
                    </tr>
                </thead>
                <tbody>
                    {% for mov in movimientos.items %}
                    <tr>
                        <td>{{ mov.fecha.strftime('%d/%m/%Y %H:%M') }}</td>
                        <td>{{ mov.producto.nombre }}</td>
                        <td>
                            {% if mov.tipo == 'entrada' %}
                            <span class="badge bg-success">Entrada</span>
                            {% else %}
                            <span class="badge bg-danger">Salida</span>
                            {% endif %}
                        </td>
                        <td>{{ mov.cantidad }}</td>
                        <td>{{ mov.motivo }}</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
    </div>
</div>
{% endblock %}''',

    "inventario/alertas.html": '''{% extends "base.html" %}
{% block title %}Alertas de Inventario - Sistema POS{% endblock %}
{% block content %}
<div class="page-header">
    <h1><i class="bi bi-exclamation-triangle"></i> Alertas de Inventario</h1>
</div>

<div class="row">
    <div class="col-md-6">
        <div class="card">
            <div class="card-header bg-danger text-white">
                <i class="bi bi-x-circle"></i> Productos Sin Stock
            </div>
            <div class="card-body">
                <ul class="list-group">
                    {% for producto, inv in productos_sin_stock %}
                    <li class="list-group-item">
                        <strong>{{ producto.nombre }}</strong> ({{ producto.codigo }})
                    </li>
                    {% endfor %}
                </ul>
            </div>
        </div>
    </div>

    <div class="col-md-6">
        <div class="card">
            <div class="card-header bg-warning">
                <i class="bi bi-exclamation-triangle"></i> Productos con Stock Bajo
            </div>
            <div class="card-body">
                <ul class="list-group">
                    {% for producto, inv in productos_bajo_stock %}
                    <li class="list-group-item">
                        <strong>{{ producto.nombre }}</strong> - Stock: {{ inv.cantidad }} / Mínimo: {{ producto.stock_minimo }}
                    </li>
                    {% endfor %}
                </ul>
            </div>
        </div>
    </div>
</div>
{% endblock %}''',

    # Cuentas por Cobrar
    "cuentas_cobrar/lista.html": '''{% extends "base.html" %}
{% block title %}Cuentas por Cobrar - Sistema POS{% endblock %}
{% block content %}
<div class="page-header">
    <h1><i class="bi bi-cash-coin"></i> Cuentas por Cobrar</h1>
</div>

<div class="row mb-3">
    <div class="col-md-6">
        <div class="card stat-card">
            <div class="card-body">
                <h5>Total Pendiente</h5>
                <h3>RD$ {{ "%.2f"|format(total_pendiente) }}</h3>
            </div>
        </div>
    </div>
    <div class="col-md-6">
        <div class="card stat-card danger">
            <div class="card-body">
                <h5>Total Vencido</h5>
                <h3>RD$ {{ "%.2f"|format(total_vencido) }}</h3>
            </div>
        </div>
    </div>
</div>

<div class="card">
    <div class="card-body">
        <div class="table-responsive">
            <table class="table table-hover">
                <thead>
                    <tr>
                        <th>Cliente</th>
                        <th>Factura</th>
                        <th>Monto Total</th>
                        <th>Saldo Pendiente</th>
                        <th>Vencimiento</th>
                        <th>Estado</th>
                        <th>Acciones</th>
                    </tr>
                </thead>
                <tbody>
                    {% for cuenta in cuentas.items %}
                    <tr>
                        <td>{{ cuenta.cliente_nombre }}</td>
                        <td>{{ cuenta.factura.numero }}</td>
                        <td>RD$ {{ "%.2f"|format(cuenta.monto_total) }}</td>
                        <td>RD$ {{ "%.2f"|format(cuenta.saldo_pendiente) }}</td>
                        <td>{{ cuenta.fecha_vencimiento.strftime('%d/%m/%Y') }}</td>
                        <td>
                            {% if cuenta.estado == 'pagada' %}
                            <span class="badge bg-success">Pagada</span>
                            {% elif cuenta.estado == 'vencida' %}
                            <span class="badge bg-danger">Vencida</span>
                            {% else %}
                            <span class="badge bg-warning">Pendiente</span>
                            {% endif %}
                        </td>
                        <td>
                            <a href="{{ url_for('cuentas_cobrar.ver', id=cuenta.id) }}" class="btn btn-sm btn-outline-primary">
                                <i class="bi bi-eye"></i>
                            </a>
                        </td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
    </div>
</div>
{% endblock %}''',

    "cuentas_cobrar/ver.html": '''{% extends "base.html" %}
{% block title %}Cuenta por Cobrar - Sistema POS{% endblock %}
{% block content %}
<div class="page-header">
    <h1><i class="bi bi-cash-coin"></i> Cuenta por Cobrar: {{ cuenta.cliente_nombre }}</h1>
</div>

<div class="row">
    <div class="col-md-8">
        <div class="card">
            <div class="card-header">Información de la Cuenta</div>
            <div class="card-body">
                <p><strong>Cliente:</strong> {{ cuenta.cliente_nombre }}</p>
                <p><strong>Factura:</strong> {{ cuenta.factura.numero }}</p>
                <p><strong>Monto Total:</strong> RD$ {{ "%.2f"|format(cuenta.monto_total) }}</p>
                <p><strong>Monto Pagado:</strong> RD$ {{ "%.2f"|format(cuenta.monto_pagado) }}</p>
                <p><strong>Saldo Pendiente:</strong> RD$ {{ "%.2f"|format(cuenta.saldo_pendiente) }}</p>
                <p><strong>Vencimiento:</strong> {{ cuenta.fecha_vencimiento.strftime('%d/%m/%Y') }}</p>
                
                <hr>
                
                <h5>Historial de Pagos</h5>
                <table class="table">
                    <thead>
                        <tr>
                            <th>Fecha</th>
                            <th>Monto</th>
                            <th>Método</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for pago in cuenta.pagos %}
                        <tr>
                            <td>{{ pago.fecha.strftime('%d/%m/%Y %H:%M') }}</td>
                            <td>RD$ {{ "%.2f"|format(pago.monto) }}</td>
                            <td>{{ pago.metodo_pago }}</td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
    </div>

    <div class="col-md-4">
        {% if cuenta.estado != 'pagada' %}
        <div class="card">
            <div class="card-header">Registrar Pago</div>
            <div class="card-body">
                <a href="{{ url_for('cuentas_cobrar.pagar', id=cuenta.id) }}" class="btn btn-primary w-100">
                    <i class="bi bi-cash"></i> Registrar Pago
                </a>
            </div>
        </div>
        {% endif %}
    </div>
</div>
{% endblock %}''',

    "cuentas_cobrar/pagar.html": '''{% extends "base.html" %}
{% block title %}Registrar Pago - Sistema POS{% endblock %}
{% block content %}
<div class="page-header">
    <h1><i class="bi bi-cash"></i> Registrar Pago</h1>
</div>

<div class="row">
    <div class="col-md-6">
        <div class="card">
            <div class="card-body">
                <form method="POST">
                    <p><strong>Cliente:</strong> {{ cuenta.cliente_nombre }}</p>
                    <p><strong>Saldo Pendiente:</strong> RD$ {{ "%.2f"|format(cuenta.saldo_pendiente) }}</p>
                    
                    <hr>
                    
                    <div class="mb-3">
                        <label for="monto" class="form-label">Monto a Pagar *</label>
                        <input type="number" class="form-control" id="monto" name="monto" 
                               step="0.01" max="{{ cuenta.saldo_pendiente }}" required>
                    </div>

                    <div class="mb-3">
                        <label for="metodo_pago" class="form-label">Método de Pago *</label>
                        <select class="form-select" id="metodo_pago" name="metodo_pago" required>
                            <option value="efectivo">Efectivo</option>
                            <option value="tarjeta">Tarjeta</option>
                            <option value="transferencia">Transferencia</option>
                            <option value="cheque">Cheque</option>
                        </select>
                    </div>

                    <div class="mb-3">
                        <label for="referencia" class="form-label">Referencia</label>
                        <input type="text" class="form-control" id="referencia" name="referencia">
                    </div>

                    <div class="mb-3">
                        <label for="observaciones" class="form-label">Observaciones</label>
                        <textarea class="form-control" id="observaciones" name="observaciones" rows="3"></textarea>
                    </div>

                    <button type="submit" class="btn btn-primary">
                        <i class="bi bi-check-circle"></i> Registrar Pago
                    </button>
                    <a href="{{ url_for('cuentas_cobrar.ver', id=cuenta.id) }}" class="btn btn-secondary">Cancelar</a>
                </form>
            </div>
        </div>
    </div>
</div>
{% endblock %}''',

    "cuentas_cobrar/vencidas.html": '''{% extends "base.html" %}
{% block title %}Cuentas Vencidas - Sistema POS{% endblock %}
{% block content %}
<div class="page-header">
    <h1><i class="bi bi-exclamation-triangle"></i> Cuentas Vencidas</h1>
</div>

<div class="alert alert-danger">
    <strong>Total Vencido:</strong> RD$ {{ "%.2f"|format(total_vencido) }}
</div>

<div class="card">
    <div class="card-body">
        <div class="table-responsive">
            <table class="table table-hover">
                <thead>
                    <tr>
                        <th>Cliente</th>
                        <th>Saldo</th>
                        <th>Vencimiento</th>
                        <th>Días Vencidos</th>
                        <th>Acciones</th>
                    </tr>
                </thead>
                <tbody>
                    {% for cuenta in cuentas.items %}
                    <tr>
                        <td>{{ cuenta.cliente_nombre }}</td>
                        <td>RD$ {{ "%.2f"|format(cuenta.saldo_pendiente) }}</td>
                        <td>{{ cuenta.fecha_vencimiento.strftime('%d/%m/%Y') }}</td>
                        <td><span class="badge bg-danger">{{ cuenta.dias_vencidos }} días</span></td>
                        <td>
                            <a href="{{ url_for('cuentas_cobrar.ver', id=cuenta.id) }}" class="btn btn-sm btn-outline-primary">
                                <i class="bi bi-eye"></i>
                            </a>
                        </td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
    </div>
</div>
{% endblock %}''',

}

# Continuar con más templates (Caja, Reportes, Contabilidad)
MORE_TEMPLATES = {
    # Caja
    "caja/index.html": '''{% extends "base.html" %}
{% block title %}Caja - Sistema POS{% endblock %}
{% block content %}
<div class="page-header">
    <h1><i class="bi bi-wallet2"></i> Gestión de Caja</h1>
</div>

{% if caja_abierta %}
<div class="alert alert-success">
    <i class="bi bi-check-circle"></i> Tienes una caja abierta desde {{ caja_abierta.fecha_apertura.strftime('%d/%m/%Y %H:%M') }}
</div>

<div class="row">
    <div class="col-md-4">
        <div class="card stat-card">
            <div class="card-body">
                <h5>Monto Inicial</h5>
                <h3>RD$ {{ "%.2f"|format(caja_abierta.monto_inicial) }}</h3>
            </div>
        </div>
    </div>
    <div class="col-md-4">
        <div class="card stat-card success">
            <div class="card-body">
                <h5>Total Ventas</h5>
                <h3>RD$ {{ "%.2f"|format(caja_abierta.total_ventas) }}</h3>
            </div>
        </div>
    </div>
    <div class="col-md-4">
        <div class="card stat-card info">
            <div class="card-body">
                <h5>Efectivo Esperado</h5>
                <h3>RD$ {{ "%.2f"|format(caja_abierta.monto_esperado) }}</h3>
            </div>
        </div>
    </div>
</div>

<div class="mt-3">
    <a href="{{ url_for('caja.cerrar') }}" class="btn btn-danger">
        <i class="bi bi-lock"></i> Cerrar Caja
    </a>
</div>
{% else %}
<div class="alert alert-warning">
    <i class="bi bi-exclamation-triangle"></i> No tienes una caja abierta.
</div>

<a href="{{ url_for('caja.abrir') }}" class="btn btn-primary">
    <i class="bi bi-unlock"></i> Abrir Caja
</a>
{% endif %}

<div class="mt-4">
    <a href="{{ url_for('caja.historial') }}" class="btn btn-outline-primary">
        <i class="bi bi-clock-history"></i> Ver Historial
    </a>
</div>
{% endblock %}''',

    "caja/abrir.html": '''{% extends "base.html" %}
{% block title %}Abrir Caja - Sistema POS{% endblock %}
{% block content %}
<div class="page-header">
    <h1><i class="bi bi-unlock"></i> Abrir Caja</h1>
</div>

<div class="row">
    <div class="col-md-6">
        <div class="card">
            <div class="card-body">
                <form method="POST">
                    <div class="mb-3">
                        <label for="monto_inicial" class="form-label">Monto Inicial *</label>
                        <input type="number" class="form-control" id="monto_inicial" name="monto_inicial" 
                               step="0.01" min="0" value="0" required>
                        <small class="form-text text-muted">Dinero en efectivo con el que inicia la caja</small>
                    </div>

                    <div class="mb-3">
                        <label for="observaciones" class="form-label">Observaciones</label>
                        <textarea class="form-control" id="observaciones" name="observaciones" rows="3"></textarea>
                    </div>

                    <button type="submit" class="btn btn-primary">
                        <i class="bi bi-unlock"></i> Abrir Caja
                    </button>
                    <a href="{{ url_for('caja.index') }}" class="btn btn-secondary">Cancelar</a>
                </form>
            </div>
        </div>
    </div>
</div>
{% endblock %}''',

    "caja/cerrar.html": '''{% extends "base.html" %}
{% block title %}Cerrar Caja - Sistema POS{% endblock %}
{% block content %}
<div class="page-header">
    <h1><i class="bi bi-lock"></i> Cerrar Caja</h1>
</div>

<div class="row">
    <div class="col-md-6">
        <div class="card">
            <div class="card-header">Resumen del Día</div>
            <div class="card-body">
                <p><strong>Monto Inicial:</strong> RD$ {{ "%.2f"|format(caja.monto_inicial) }}</p>
                <p><strong>Total Efectivo:</strong> RD$ {{ "%.2f"|format(caja.total_efectivo) }}</p>
                <p><strong>Total Tarjeta:</strong> RD$ {{ "%.2f"|format(caja.total_tarjeta) }}</p>
                <p><strong>Total Transferencia:</strong> RD$ {{ "%.2f"|format(caja.total_transferencia) }}</p>
                <p><strong>Total Ventas:</strong> RD$ {{ "%.2f"|format(caja.total_ventas) }}</p>
                <p class="h5"><strong>Efectivo Esperado:</strong> RD$ {{ "%.2f"|format(caja.monto_esperado) }}</p>
                
                <hr>
                
                <form method="POST">
                    <div class="mb-3">
                        <label for="monto_contado" class="form-label">Efectivo Contado *</label>
                        <input type="number" class="form-control" id="monto_contado" name="monto_contado" 
                               step="0.01" required>
                        <small class="form-text text-muted">Dinero en efectivo realmente contado</small>
                    </div>

                    <div class="mb-3">
                        <label for="observaciones" class="form-label">Observaciones</label>
                        <textarea class="form-control" id="observaciones" name="observaciones" rows="3"></textarea>
                    </div>

                    <button type="submit" class="btn btn-danger">
                        <i class="bi bi-lock"></i> Cerrar Caja
                    </button>
                    <a href="{{ url_for('caja.index') }}" class="btn btn-secondary">Cancelar</a>
                </form>
            </div>
        </div>
    </div>
</div>
{% endblock %}''',

    "caja/historial.html": '''{% extends "base.html" %}
{% block title %}Historial de Caja - Sistema POS{% endblock %}
{% block content %}
<div class="page-header">
    <h1><i class="bi bi-clock-history"></i> Historial de Cierres de Caja</h1>
</div>

<div class="card">
    <div class="card-body">
        <div class="table-responsive">
            <table class="table table-hover">
                <thead>
                    <tr>
                        <th>Cajero</th>
                        <th>Apertura</th>
                        <th>Cierre</th>
                        <th>Monto Inicial</th>
                        <th>Total Ventas</th>
                        <th>Diferencia</th>
                        <th>Acciones</th>
                    </tr>
                </thead>
                <tbody>
                    {% for cierre in cierres.items %}
                    <tr>
                        <td>{{ cierre.cajero.nombre_completo }}</td>
                        <td>{{ cierre.fecha_apertura.strftime('%d/%m/%Y %H:%M') }}</td>
                        <td>{{ cierre.fecha_cierre.strftime('%d/%m/%Y %H:%M') }}</td>
                        <td>RD$ {{ "%.2f"|format(cierre.monto_inicial) }}</td>
                        <td>RD$ {{ "%.2f"|format(cierre.total_ventas) }}</td>
                        <td>
                            {% if cierre.diferencia == 0 %}
                            <span class="badge bg-success">RD$ 0.00</span>
                            {% else %}
                            <span class="badge bg-warning">RD$ {{ "%.2f"|format(cierre.diferencia) }}</span>
                            {% endif %}
                        </td>
                        <td>
                            <a href="{{ url_for('caja.ver_cierre', id=cierre.id) }}" class="btn btn-sm btn-outline-primary">
                                <i class="bi bi-eye"></i>
                            </a>
                        </td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
    </div>
</div>
{% endblock %}''',

    "caja/ver_cierre.html": '''{% extends "base.html" %}
{% block title %}Cierre de Caja - Sistema POS{% endblock %}
{% block content %}
<div class="page-header">
    <h1><i class="bi bi-receipt"></i> Cierre de Caja</h1>
</div>

<div class="card">
    <div class="card-body">
        <p><strong>Cajero:</strong> {{ cierre.cajero.nombre_completo }}</p>
        <p><strong>Apertura:</strong> {{ cierre.fecha_apertura.strftime('%d/%m/%Y %H:%M') }}</p>
        <p><strong>Cierre:</strong> {{ cierre.fecha_cierre.strftime('%d/%m/%Y %H:%M') }}</p>
        
        <hr>
        
        <h5>Resumen</h5>
        <p><strong>Monto Inicial:</strong> RD$ {{ "%.2f"|format(cierre.monto_inicial) }}</p>
        <p><strong>Total Efectivo:</strong> RD$ {{ "%.2f"|format(cierre.total_efectivo) }}</p>
        <p><strong>Total Tarjeta:</strong> RD$ {{ "%.2f"|format(cierre.total_tarjeta) }}</p>
        <p><strong>Total Transferencia:</strong> RD$ {{ "%.2f"|format(cierre.total_transferencia) }}</p>
        <p><strong>Total Ventas:</strong> RD$ {{ "%.2f"|format(cierre.total_ventas) }}</p>
        <p><strong>Monto Esperado:</strong> RD$ {{ "%.2f"|format(cierre.monto_esperado) }}</p>
        <p><strong>Monto Contado:</strong> RD$ {{ "%.2f"|format(cierre.monto_contado) }}</p>
        <p class="h5"><strong>Diferencia:</strong> RD$ {{ "%.2f"|format(cierre.diferencia) }}</p>
        
        {% if cierre.observaciones %}
        <p><strong>Observaciones:</strong> {{ cierre.observaciones }}</p>
        {% endif %}
    </div>
</div>
{% endblock %}''',

    # Reportes
    "reportes/index.html": '''{% extends "base.html" %}
{% block title %}Reportes - Sistema POS{% endblock %}
{% block content %}
<div class="page-header">
    <h1><i class="bi bi-graph-up"></i> Reportes</h1>
</div>

<div class="row">
    <div class="col-md-4 mb-3">
        <div class="card">
            <div class="card-body text-center">
                <i class="bi bi-box" style="font-size: 48px; color: var(--primary-color);"></i>
                <h5 class="mt-3">Reporte de Inventario</h5>
                <a href="{{ url_for('reportes.inventario') }}" class="btn btn-primary mt-2">Ver Reporte</a>
            </div>
        </div>
    </div>

    <div class="col-md-4 mb-3">
        <div class="card">
            <div class="card-body text-center">
                <i class="bi bi-receipt" style="font-size: 48px; color: var(--success-color);"></i>
                <h5 class="mt-3">Reporte de Ventas</h5>
                <a href="{{ url_for('reportes.ventas') }}" class="btn btn-primary mt-2">Ver Reporte</a>
            </div>
        </div>
    </div>

    <div class="col-md-4 mb-3">
        <div class="card">
            <div class="card-body text-center">
                <i class="bi bi-cash-coin" style="font-size: 48px; color: var(--warning-color);"></i>
                <h5 class="mt-3">Cuentas por Cobrar</h5>
                <a href="{{ url_for('reportes.cuentas_cobrar') }}" class="btn btn-primary mt-2">Ver Reporte</a>
            </div>
        </div>
    </div>

    <div class="col-md-4 mb-3">
        <div class="card">
            <div class="card-body text-center">
                <i class="bi bi-bar-chart" style="font-size: 48px; color: var(--info-color);"></i>
                <h5 class="mt-3">Productos Más Vendidos</h5>
                <a href="{{ url_for('reportes.productos_mas_vendidos') }}" class="btn btn-primary mt-2">Ver Reporte</a>
            </div>
        </div>
    </div>
</div>
{% endblock %}''',

    # Placeholder templates para completar el sistema
    "reportes/inventario.html": '''{% extends "base.html" %}
{% block title %}Reporte de Inventario{% endblock %}
{% block content %}<h1>Reporte de Inventario</h1>
<p>Total productos: {{ total_productos }}</p>{% endblock %}''',

    "reportes/ventas.html": '''{% extends "base.html" %}
{% block title %}Reporte de Ventas{% endblock %}
{% block content %}<h1>Reporte de Ventas</h1>
<p>Total facturas: {{ total_facturas }}</p>{% endblock %}''',

    "reportes/cuentas_cobrar.html": '''{% extends "base.html" %}
{% block title %}Reporte Cuentas por Cobrar{% endblock %}
{% block content %}<h1>Reporte Cuentas por Cobrar</h1>
<p>Total por cobrar: RD$ {{ "%.2f"|format(total_por_cobrar) }}</p>{% endblock %}''',

    "reportes/productos_mas_vendidos.html": '''{% extends "base.html" %}
{% block title %}Productos Más Vendidos{% endblock %}
{% block content %}<h1>Productos Más Vendidos</h1>{% endblock %}''',

    # Contabilidad
    "contabilidad/index.html": '''{% extends "base.html" %}
{% block title %}Contabilidad - Sistema POS{% endblock %}
{% block content %}
<div class="page-header">
    <h1><i class="bi bi-calculator"></i> Contabilidad</h1>
</div>

<div class="row">
    <div class="col-md-6 mb-3">
        <div class="card">
            <div class="card-body text-center">
                <i class="bi bi-arrow-left-right" style="font-size: 48px; color: var(--primary-color);"></i>
                <h5 class="mt-3">Movimientos Contables</h5>
                <a href="{{ url_for('contabilidad.movimientos') }}" class="btn btn-primary mt-2">Ver Movimientos</a>
            </div>
        </div>
    </div>

    <div class="col-md-6 mb-3">
        <div class="card">
            <div class="card-body text-center">
                <i class="bi bi-list" style="font-size: 48px; color: var(--success-color);"></i>
                <h5 class="mt-3">Balance General</h5>
                <a href="{{ url_for('contabilidad.balance_general') }}" class="btn btn-primary mt-2">Ver Balance</a>
            </div>
        </div>
    </div>
</div>
{% endblock %}''',

    "contabilidad/movimientos.html": '''{% extends "base.html" %}
{% block title %}Movimientos Contables{% endblock %}
{% block content %}<h1>Movimientos Contables</h1>{% endblock %}''',

    "contabilidad/categorias.html": '''{% extends "base.html" %}
{% block title %}Categorías Contables{% endblock %}
{% block content %}<h1>Categorías Contables</h1>{% endblock %}''',

    "contabilidad/balance_general.html": '''{% extends "base.html" %}
{% block title %}Balance General{% endblock %}
{% block content %}<h1>Balance General</h1>
<p>Total Activos: RD$ {{ "%.2f"|format(total_activos) }}</p>
<p>Total Pasivos: RD$ {{ "%.2f"|format(total_pasivos) }}</p>{% endblock %}''',
}

def crear_templates():
    """Crear todos los templates necesarios"""
    todos_templates = {**TEMPLATES, **MORE_TEMPLATES}
    
    for ruta, contenido in todos_templates.items():
        filepath = os.path.join(BASE_DIR, ruta)
        dirpath = os.path.dirname(filepath)
        
        # Crear directorio si no existe
        os.makedirs(dirpath, exist_ok=True)
        
        # Crear archivo
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(contenido)
        
        print(f"✓ Creado: {filepath}")

if __name__ == '__main__':
    print("Generando templates HTML...")
    crear_templates()
    print("\n✓ Todos los templates han sido creados exitosamente!")
