# Sistema POS (Punto de Venta)

Sistema completo de Punto de Venta desarrollado con Flask, SQLAlchemy y Bootstrap. Incluye gestión de inventario, facturación, cuentas por cobrar, caja y contabilidad.

## Características Principales

### 🔐 Autenticación y Usuarios
- Sistema de login seguro con Flask-Login
- Tres niveles de acceso: Administrador, Gerente y Cajero
- Gestión de permisos por rol
- Sistema de licencias para activación única

### 📦 Gestión de Productos e Inventario
- CRUD completo de productos
- Control de stock en tiempo real
- Registro de movimientos de inventario (entradas/salidas)
- Alertas de stock bajo
- Reportes de inventario

### 💰 Sistema de Facturación
- Creación de facturas con múltiples productos
- Soporte para múltiples métodos de pago
- Cálculo automático de ITBIS (18%)
- Descuentos por producto y factura
- Impresión de facturas

### 📊 Cuentas por Cobrar
- Registro de ventas a crédito
- Gestión de pagos parciales y totales
- Control de facturas vencidas
- Historial de pagos
- Reportes de cuentas por cobrar

### 💵 Gestión de Caja
- Apertura y cierre de caja
- Registro de movimientos diarios
- Arqueo de caja
- Historial de cierres
- Reportes de efectivo

### 📈 Reportes y Estadísticas
- Reporte de inventario actual
- Reporte de ventas por período
- Productos más vendidos
- Estado de cuentas por cobrar
- Balance general

### 📚 Contabilidad
- Registro automático de movimientos contables
- Categorías de ingresos y gastos
- Balance general
- Estado de resultados

## Tecnologías Utilizadas

- **Backend**: Flask 2.3+
- **Base de Datos**: SQLAlchemy con SQLite (puede cambiar a PostgreSQL/MySQL)
- **Autenticación**: Flask-Login
- **Frontend**: HTML5, CSS3, Bootstrap 5
- **Iconos**: Bootstrap Icons
- **Python**: 3.8+

## Instalación

### 1. Clonar el repositorio
```bash
git clone <url-del-repositorio>
cd Sitema-full
```

### 2. Crear entorno virtual
```bash
python3 -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
```

### 3. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno
```bash
cp .env.example .env
# Editar .env con tus configuraciones
```

### 5. Inicializar la base de datos
```bash
python app.py
```

El sistema creará automáticamente:
- Base de datos con todas las tablas
- Usuario administrador por defecto:
  - **Usuario**: admin
  - **Contraseña**: admin123
  - **⚠️ Cambiar inmediatamente en producción**

## Uso

### Iniciar el servidor
```bash
python app.py
```

La aplicación estará disponible en: `http://localhost:5000`

### Primer inicio
1. Acceder con las credenciales de administrador
2. Cambiar la contraseña del administrador
3. Activar licencia del sistema
4. Crear usuarios adicionales
5. Configurar productos e inventario inicial

## Estructura del Proyecto

```
Sitema-full/
├── app.py                  # Aplicación principal
├── config.py              # Configuración
├── requirements.txt       # Dependencias
├── .env.example          # Plantilla de variables de entorno
├── .gitignore
├── README.md
│
├── models/               # Modelos de base de datos
│   ├── __init__.py
│   ├── usuario.py       # Usuarios y autenticación
│   ├── producto.py      # Productos
│   ├── inventario.py    # Inventario y movimientos
│   ├── factura.py       # Facturas y detalles
│   ├── cuenta_cobrar.py # Cuentas por cobrar
│   ├── cierre_caja.py   # Cierres de caja
│   ├── contabilidad.py  # Contabilidad
│   └── licencia.py      # Sistema de licencias
│
├── routes/              # Rutas de la aplicación
│   ├── __init__.py
│   ├── auth.py         # Autenticación
│   ├── productos.py    # Gestión de productos
│   ├── facturas.py     # Facturación
│   ├── inventario.py   # Inventario
│   ├── cuentas_cobrar.py # Cuentas por cobrar
│   ├── cajeros.py      # Caja
│   ├── reportes.py     # Reportes
│   └── contabilidad.py # Contabilidad
│
└── templates/          # Plantillas HTML
    ├── base.html
    ├── auth/
    ├── productos/
    ├── facturas/
    ├── inventario/
    ├── cuentas_cobrar/
    ├── caja/
    ├── reportes/
    └── contabilidad/
```

## Roles y Permisos

### 👨‍💼 Administrador
- Acceso completo al sistema
- Gestión de usuarios
- Configuración del sistema
- Activación de licencias
- Todos los reportes

### 👔 Gerente
- Gestión de productos e inventario
- Facturación
- Cuentas por cobrar
- Reportes
- Cierre de caja

### 👨‍💻 Cajero
- Facturación
- Consulta de productos
- Apertura/cierre de caja personal
- Reportes básicos

## Características Técnicas

### Seguridad
- Contraseñas hasheadas con Werkzeug
- Protección CSRF en formularios
- Validación de sesiones
- Control de acceso por roles
- Sistema de licencias

### Base de Datos
- Relaciones entre tablas bien definidas
- Integridad referencial
- Índices para optimización
- Timestamps automáticos

### API Endpoints
Todas las rutas están protegidas con autenticación:
- `/auth/*` - Autenticación
- `/productos/*` - Productos
- `/facturas/*` - Facturación
- `/inventario/*` - Inventario
- `/cuentas-cobrar/*` - Cuentas por cobrar
- `/caja/*` - Gestión de caja
- `/reportes/*` - Reportes
- `/contabilidad/*` - Contabilidad

## Desarrollo

### Agregar nuevas funcionalidades
1. Crear modelo en `models/` si es necesario
2. Crear rutas en `routes/`
3. Crear plantillas en `templates/`
4. Actualizar navegación en `base.html`

### Migraciones de Base de Datos
Si modificas los modelos:
```bash
# Eliminar base de datos actual (⚠️ pérdida de datos)
rm pos_system.db

# Reiniciar aplicación para recrear
python app.py
```

Para producción, usar Flask-Migrate o Alembic.

## Backup

Se recomienda hacer backups regulares de:
- Base de datos (`pos_system.db`)
- Archivo `.env` con configuraciones
- Carpeta `backups/` si se implementa

## Solución de Problemas

### Error de base de datos
```bash
# Eliminar y recrear
rm pos_system.db
python app.py
```

### Error de dependencias
```bash
pip install --upgrade -r requirements.txt
```

### Puerto en uso
Cambiar el puerto en `app.py`:
```python
app.run(debug=True, port=5001)
```

## Contribuir

1. Fork el proyecto
2. Crear rama de feature (`git checkout -b feature/NuevaCaracteristica`)
3. Commit cambios (`git commit -m 'Agregar nueva característica'`)
4. Push a la rama (`git push origin feature/NuevaCaracteristica`)
5. Abrir Pull Request

## Licencia

Sistema propietario con licencia de pago único. Contactar para adquirir licencia.

## Soporte

Para soporte técnico, contactar a través de:
- Email: soporte@sistema-pos.com
- Teléfono: 809-000-0000

## Changelog

### v1.0.0 (2025-12-15)
- Lanzamiento inicial
- Gestión completa de productos e inventario
- Sistema de facturación
- Cuentas por cobrar
- Gestión de caja
- Reportes básicos
- Sistema de contabilidad
- Sistema de licencias

---

Desarrollado con ❤️ para pequeñas y medianas empresas dominicanas
