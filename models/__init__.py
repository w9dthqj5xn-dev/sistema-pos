from extensions import db

# Importar todos los modelos aquí para facilitar el acceso
from models.usuario import Usuario
from models.producto import Producto
from models.inventario import Inventario, MovimientoInventario
from models.factura import Factura, DetalleFactura
from models.cuenta_cobrar import CuentaCobrar, PagoCuenta
from models.cierre_caja import CierreCaja, MovimientoCaja
from models.contabilidad import CategoriaContable, MovimientoContable
from models.licencia import Licencia
