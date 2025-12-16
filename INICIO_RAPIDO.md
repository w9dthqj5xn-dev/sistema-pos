# 🚀 Guía de Inicio Rápido - Sistema POS

## Inicio Rápido en 5 Minutos

### Paso 1: Instalar Dependencias
```bash
pip install -r requirements.txt
```

### Paso 2: Iniciar el Sistema
```bash
python app.py
```

### Paso 3: Acceder al Sistema
Abre tu navegador en: **http://localhost:5000**

### Paso 4: Iniciar Sesión
```
Usuario: admin
Contraseña: admin123
```

### Paso 5: Comenzar a Usar
1. **Cambiar contraseña** (recomendado)
2. **Crear productos** en Productos → Nuevo Producto
3. **Abrir caja** en Caja → Abrir Caja
4. **Crear primera factura** en Facturas → Nueva Factura

---

## 📋 Flujo de Trabajo Diario

### Mañana (Inicio del día)
1. Iniciar sesión
2. Ir a **Caja** → **Abrir Caja**
3. Ingresar monto inicial en efectivo
4. Confirmar apertura

### Durante el Día (Ventas)
1. Ir a **Facturas** → **Nueva Factura**
2. Ingresar nombre del cliente
3. Agregar productos
4. Seleccionar método de pago
5. Confirmar factura

### Tarde (Cierre del día)
1. Contar efectivo en caja
2. Ir a **Caja** → **Cerrar Caja**
3. Ingresar monto contado
4. El sistema calcula diferencia automáticamente
5. Confirmar cierre

---

## 🎯 Casos de Uso Comunes

### Crear un Producto Nuevo
```
Productos → Nuevo Producto
├─ Código: ABC123
├─ Nombre: Producto de Ejemplo
├─ Precio Compra: 50.00
├─ Precio Venta: 75.00
├─ Stock Inicial: 100
├─ Aplica ITBIS: ✓
└─ Guardar
```

### Hacer una Venta
```
Facturas → Nueva Factura
├─ Cliente: Juan Pérez
├─ Productos:
│   ├─ Buscar y agregar producto
│   ├─ Cantidad: 2
│   └─ Total se calcula automático
├─ Método de Pago: Efectivo
└─ Crear Factura
```

### Venta a Crédito
```
Facturas → Nueva Factura
├─ Cliente: María García
├─ Productos: (agregar productos)
├─ Método de Pago: Crédito
├─ Días de Plazo: 30
└─ Crear Factura
(Se crea automáticamente cuenta por cobrar)
```

### Cobrar una Cuenta
```
Cuentas por Cobrar → Ver Cuenta
├─ Registrar Pago
├─ Monto: 500.00
├─ Método: Efectivo
└─ Confirmar
```

### Ajustar Inventario
```
Inventario → Ajustar (botón en producto)
├─ Stock Actual: 50
├─ Nueva Cantidad: 45
├─ Motivo: Daño o pérdida
├─ Observaciones: 5 unidades dañadas
└─ Guardar Ajuste
```

---

## 🔍 Atajos Útiles

### Navegación Rápida
- **Alt + F** → Facturas
- **Alt + P** → Productos
- **Alt + I** → Inventario
- **Alt + C** → Cuentas por Cobrar
- **Alt + J** → Caja (caJa)

### Buscar Productos
- En factura: Escribe código o nombre
- Se autocompletará con los primeros caracteres

---

## ⚠️ Advertencias Importantes

### ❌ NO HACER
1. ❌ No cerrar la ventana del navegador sin cerrar caja
2. ❌ No modificar precios de productos con ventas pendientes
3. ❌ No eliminar productos con stock o ventas
4. ❌ No anular facturas sin autorización de gerente

### ✅ HACER
1. ✅ Hacer backup regular de la base de datos
2. ✅ Cambiar contraseña por defecto
3. ✅ Cerrar caja al final del día
4. ✅ Revisar stock bajo periódicamente
5. ✅ Verificar cuentas vencidas semanalmente

---

## 🆘 Solución de Problemas

### Error: "No puedes abrir caja"
**Solución:** Ya tienes una caja abierta. Ciérrala primero.

### Error: "Stock insuficiente"
**Solución:** El producto no tiene suficiente stock. Ajusta inventario.

### Error: "Usuario o contraseña incorrectos"
**Solución:** Verifica las credenciales. Usuario por defecto: admin / admin123

### La factura no calcula bien el total
**Solución:** Verifica que los productos tengan precios correctos y que el ITBIS esté configurado.

### No puedo anular una factura
**Solución:** Solo gerentes y administradores pueden anular facturas.

---

## 📊 Reportes Disponibles

### Reporte de Inventario
- Stock actual de todos los productos
- Valor total del inventario
- Productos con stock bajo
- **Ubicación:** Reportes → Inventario

### Reporte de Ventas
- Ventas por período
- Ventas por método de pago
- Total de ITBIS
- **Ubicación:** Reportes → Ventas

### Productos Más Vendidos
- Top productos por cantidad
- Top productos por monto
- **Ubicación:** Reportes → Productos Más Vendidos

### Cuentas por Cobrar
- Total pendiente de cobro
- Cuentas vencidas
- Antigüedad de saldos
- **Ubicación:** Reportes → Cuentas por Cobrar

---

## 🔐 Gestión de Usuarios

### Crear Usuario (Solo Admin)
```
Configuración → Usuarios → Nuevo Usuario
├─ Username: cajero1
├─ Nombre: Pedro Martínez
├─ Email: pedro@empresa.com
├─ Rol: Cajero
└─ Guardar
```

### Cambiar Contraseña
```
Mi Perfil (esquina superior derecha)
├─ Cambiar Contraseña
├─ Contraseña Actual
├─ Nueva Contraseña
└─ Confirmar
```

---

## 💡 Consejos Pro

1. **Usa códigos de barras** para productos de venta rápida
2. **Configura categorías** para organizar mejor tu inventario
3. **Revisa alertas** de stock bajo al inicio del día
4. **Exporta reportes** antes de fin de mes
5. **Haz backup** de la base de datos semanalmente

---

## 📞 ¿Necesitas Ayuda?

- **Manual Completo:** Ver README.md
- **Documentación:** Ver RESUMEN_ARCHIVOS.md
- **Soporte:** soporte@sistema-pos.com
- **Teléfono:** 809-000-0000

---

**¡Listo para comenzar a vender! 🎉**
