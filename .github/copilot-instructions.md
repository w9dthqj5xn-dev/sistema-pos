# Sistema POS - Copilot Instructions

## Descripción del Proyecto

Este es un sistema completo de Punto de Venta (POS) desarrollado con Flask para pequeñas y medianas empresas. El sistema incluye gestión de inventario, facturación, cuentas por cobrar, caja y contabilidad.

## Arquitectura

### Stack Tecnológico
- **Backend**: Flask 3.0
- **Base de Datos**: SQLAlchemy con SQLite (configurable a PostgreSQL/MySQL)
- **Autenticación**: Flask-Login
- **Frontend**: HTML5, CSS3, Bootstrap 5, jQuery
- **Python**: 3.8+

### Estructura del Proyecto

```
Sitema-full/
├── app.py                 # Aplicación principal Flask
├── config.py             # Configuración (Dev/Prod/Test)
├── requirements.txt      # Dependencias Python
├── models/              # Modelos SQLAlchemy
│   ├── usuario.py       # Autenticación y roles
│   ├── producto.py      # Productos del inventario
│   ├── inventario.py    # Stock y movimientos
│   ├── factura.py       # Facturas y detalles
│   ├── cuenta_cobrar.py # Cuentas por cobrar
│   ├── cierre_caja.py   # Gestión de caja
│   ├── contabilidad.py  # Movimientos contables
│   └── licencia.py      # Sistema de licencias
├── routes/              # Blueprints de Flask
│   ├── auth.py         # Login/logout/licencias
│   ├── productos.py    # CRUD productos
│   ├── facturas.py     # Facturación
│   ├── inventario.py   # Gestión de stock
│   ├── cuentas_cobrar.py # Cuentas por cobrar
│   ├── cajeros.py      # Apertura/cierre caja
│   ├── reportes.py     # Reportes diversos
│   └── contabilidad.py # Movimientos contables
└── templates/          # Plantillas Jinja2
    ├── base.html       # Template base
    ├── auth/           # Login y licencias
    ├── productos/      # Gestión de productos
    ├── facturas/       # Facturación
    ├── inventario/     # Inventario
    ├── cuentas_cobrar/ # Cuentas por cobrar
    ├── caja/           # Gestión de caja
    ├── reportes/       # Reportes
    └── contabilidad/   # Contabilidad
```

## Modelos de Datos

### Usuario
- Autenticación con contraseñas hasheadas
- Roles: admin, gerente, cajero
- Control de permisos por rol
- Tracking de último acceso

### Producto
- Código único (SKU/código de barras)
- Precios de compra y venta
- Control de ITBIS (18%)
- Stock mínimo para alertas
- Categorización

### Inventario
- Stock actual por producto
- Movimientos de entrada/salida
- Trazabilidad completa
- Alertas de stock bajo

### Factura
- Numeración secuencial automática
- Múltiples productos por factura
- Cálculo automático de ITBIS y descuentos
- Métodos de pago: efectivo, tarjeta, transferencia, crédito
- Anulación con devolución de stock

### Cuenta por Cobrar
- Generación automática para ventas a crédito
- Control de vencimientos
- Pagos parciales y totales
- Historial de pagos

### Cierre de Caja
- Apertura con monto inicial
- Registro de todas las transacciones
- Arqueo de caja
- Cálculo automático de diferencias

### Contabilidad
- Categorías contables (activos, pasivos, ingresos, gastos, capital)
- Movimientos de débito y crédito
- Registro automático desde ventas
- Balance general

### Licencia
- Activación de pago único
- Códigos de licencia con hash SHA-256
- Validación de formato
- Licencias perpetuas o temporales

## Flujos Principales

### Proceso de Venta
1. Cajero abre caja con monto inicial
2. Crea factura seleccionando productos
3. Sistema verifica stock disponible
4. Calcula ITBIS y totales automáticamente
5. Registra venta según método de pago:
   - Efectivo/Tarjeta/Transferencia: Actualiza caja
   - Crédito: Crea cuenta por cobrar
6. Descuenta productos del inventario
7. Registra movimientos contables
8. Al final del día, cierra caja con arqueo

### Gestión de Inventario
1. Productos se crean con stock inicial
2. Cada venta descuenta automáticamente
3. Ajustes manuales registran movimientos
4. Sistema genera alertas de stock bajo
5. Historial completo de movimientos

### Cuentas por Cobrar
1. Factura a crédito genera cuenta automáticamente
2. Sistema calcula fecha de vencimiento
3. Actualiza estado (pendiente/vencida) automáticamente
4. Permite pagos parciales o totales
5. Registro contable de cada pago

## Reglas de Negocio

### Permisos por Rol

**Admin**:
- Acceso completo
- Gestión de usuarios
- Activación de licencias
- Eliminar productos
- Gestión de categorías contables

**Gerente**:
- Todo excepto gestión de licencias
- Crear/editar productos
- Anular facturas
- Ver todos los reportes
- Ajustar inventario
- Ver contabilidad

**Cajero**:
- Crear facturas
- Consultar productos
- Abrir/cerrar su propia caja
- Ver reportes básicos

### Validaciones Importantes

1. **Stock**: No permitir ventas si no hay stock suficiente
2. **Precios**: Advertir si precio venta < precio compra
3. **Caja**: Un cajero solo puede tener una caja abierta
4. **Anulación**: Solo gerente/admin puede anular facturas
5. **Licencia**: Sistema debe tener licencia activa para funcionar
6. **Pagos**: Monto de pago no puede exceder saldo pendiente

## Cálculos

### ITBIS (Impuesto)
```python
# Si producto aplica ITBIS
itbis = subtotal * 0.18
total = subtotal + itbis

# Precio con ITBIS incluido
precio_con_itbis = precio_venta * 1.18
```

### Factura
```python
subtotal = sum(cantidad * precio_unitario - descuento_linea)
itbis = sum(subtotal_linea * 0.18) # Solo productos con ITBIS
total = subtotal + itbis - descuento_general
```

### Cierre de Caja
```python
monto_esperado = monto_inicial + total_efectivo
diferencia = monto_contado - monto_esperado
```

## Endpoints API (JSON)

### Productos
- `GET /productos/api/buscar?q=<termino>` - Buscar productos
- `GET /productos/api/<id>` - Detalle de producto

## Estilos y UI

### Colores Principales
- Primary: #2563eb (azul)
- Success: #10b981 (verde)
- Danger: #ef4444 (rojo)
- Warning: #f59e0b (amarillo)
- Info: #06b6d4 (cyan)

### Iconografía (Bootstrap Icons)
- Facturas: bi-receipt
- Productos: bi-box-seam
- Inventario: bi-box
- Cuentas por Cobrar: bi-cash-coin
- Caja: bi-wallet2
- Reportes: bi-graph-up
- Contabilidad: bi-calculator

### Componentes Comunes
- Cards con sombra sutil
- Tablas con hover effect
- Badges para estados
- Botones con iconos
- Alertas dismissible
- Formularios con validación

## Base de Datos

### Migraciones
El sistema usa SQLAlchemy con `db.create_all()`. Para producción, se recomienda Flask-Migrate.

### Relaciones
- Usuario -> Facturas (1:N)
- Usuario -> Movimientos Caja (1:N)
- Producto -> Inventario (1:1)
- Producto -> Movimientos Inventario (1:N)
- Factura -> DetalleFactura (1:N)
- Factura -> CuentaCobrar (1:1)
- CuentaCobrar -> Pagos (1:N)
- CierreCaja -> Movimientos (1:N)

## Convenciones de Código

### Python
- PEP 8 para estilo
- Docstrings en español
- Type hints donde sea apropiado
- Nombres de variables en español

### Templates
- Jinja2 con herencia de base.html
- Bloques: title, content, extra_css, extra_js
- Flash messages con categorías Bootstrap
- Formularios con CSRF protection

### SQL/SQLAlchemy
- Nombres de tablas en plural
- Timestamps en UTC
- Soft deletes (campo activo)
- Índices en campos de búsqueda frecuente

## Seguridad

### Autenticación
- Contraseñas hasheadas con Werkzeug
- Flask-Login para gestión de sesiones
- Decorador @login_required en rutas protegidas
- Verificación de roles para acciones sensibles

### Validaciones
- Validación de entrada en formularios
- Sanitización de queries SQL (SQLAlchemy ORM)
- Verificación de permisos antes de acciones

## Testing

### Setup de Test
```python
# Crear usuario de prueba
from models.usuario import Usuario
usuario = Usuario(username='test', rol='admin', activo=True)
usuario.set_password('test123')
```

### Datos de Demo
```python
# Usuario por defecto
username: admin
password: admin123
rol: admin
```

## Deployment

### Variables de Entorno Requeridas
```
FLASK_ENV=production
SECRET_KEY=<clave-secreta-fuerte>
DATABASE_URL=<url-base-datos>
```

### Comandos de Inicio
```bash
# Instalar dependencias
pip install -r requirements.txt

# Iniciar servidor
python app.py
```

## Mejoras Futuras

### Funcionalidades Pendientes
- [ ] Gestión de proveedores
- [ ] Órdenes de compra
- [ ] Códigos de barra
- [ ] Impresora térmica
- [ ] Backup automático
- [ ] Multi-sucursal
- [ ] Dashboard con gráficos
- [ ] Exportación a Excel/PDF
- [ ] Notificaciones por email
- [ ] API REST completa

### Optimizaciones
- [ ] Caché de consultas frecuentes
- [ ] Paginación en reportes grandes
- [ ] Índices adicionales en BD
- [ ] Compresión de respuestas
- [ ] CDN para assets estáticos

## Soporte

Para preguntas o problemas:
- Email: soporte@sistema-pos.com
- Teléfono: 809-000-0000

## Notas Importantes

1. **Facturación**: El número de factura es secuencial y se genera automáticamente
2. **Inventario**: Cada venta descuenta automáticamente del stock
3. **Caja**: Un cajero solo puede tener una caja abierta a la vez
4. **Licencia**: El sistema requiere licencia activa para funcionar
5. **ITBIS**: Se aplica automáticamente a productos marcados (18%)
6. **Moneda**: Sistema configurado para República Dominicana (RD$)

## Licencia

Sistema propietario. Requiere licencia de pago único para uso.

---

**Última actualización**: 15 de diciembre de 2025
**Versión**: 1.0.0
