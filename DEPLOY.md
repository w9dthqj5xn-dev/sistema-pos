# Guía de Deployment en Render

## Pasos para Desplegar

### 1. Preparar Repositorio Git

```bash
cd "/Users/ing.carlosjimenez/Library/Mobile Documents/com~apple~CloudDocs/Proyectos/Sitema-full"
git init
git add .
git commit -m "Initial commit - Sistema POS"
```

### 2. Subir a GitHub

1. Crear repositorio en GitHub (puede ser privado)
2. Conectar y subir:
```bash
git remote add origin https://github.com/TU_USUARIO/sistema-pos.git
git branch -M main
git push -u origin main
```

### 3. Configurar en Render

1. Ir a [render.com](https://render.com) y crear cuenta
2. Click en "New +" → "Blueprint"
3. Conectar tu repositorio de GitHub
4. Render detectará automáticamente el `render.yaml`
5. Click en "Apply"

### 4. Variables de Entorno (Opcional)

Render creará automáticamente:
- `DATABASE_URL` (PostgreSQL)
- `SECRET_KEY` (generada automáticamente)

Puedes agregar manualmente:
- `LICENSE_KEY` (si necesitas activación)

### 5. Acceder a la Aplicación

Render te dará una URL como:
`https://sistema-pos.onrender.com`

**Usuarios por defecto:**
- Username: `admin`
- Password: `admin123`

⚠️ **IMPORTANTE:** Cambiar contraseña inmediatamente en producción

## Base de Datos

Render creará automáticamente:
- PostgreSQL gratuito (500 MB)
- Las tablas se crean automáticamente al primer inicio
- Los usuarios por defecto se crean automáticamente

## Free Tier de Render

**Incluye:**
- 750 horas/mes de servicio web
- PostgreSQL con 1 GB de almacenamiento
- SSL automático
- Actualizaciones automáticas desde Git

**Limitaciones:**
- El servicio se duerme después de 15 min de inactividad
- Primera carga puede tardar ~30 segundos

## Actualizar la Aplicación

```bash
git add .
git commit -m "Descripción de cambios"
git push
```

Render desplegará automáticamente los cambios.

## Troubleshooting

### Error de conexión a base de datos
- Verificar que `DATABASE_URL` esté configurada
- Render puede tardar unos minutos en provisionar la BD

### Aplicación no inicia
- Revisar logs en Render dashboard
- Verificar que todas las dependencias estén en `requirements.txt`

### Cambios no se reflejan
- Hacer commit y push de todos los cambios
- Verificar en Render que el deploy se completó

## Monitoreo

En Render dashboard puedes ver:
- Logs en tiempo real
- Métricas de uso
- Estado del servicio
- Historial de deploys

## Backups

**Base de datos:**
- Render hace backups automáticos (Free tier: 7 días)
- Puedes hacer backup manual con `pg_dump`

## Costos

**Free Tier:** $0/mes
- Ideal para desarrollo y pruebas
- Límite de inactividad

**Starter:** $7/mes por servicio
- Sin límite de inactividad
- Más recursos

---

**Fecha:** 15 de diciembre de 2025
**Versión:** 1.0.0
