-- ============================================================================
-- Esquema de base de datos: Sistema Bancario de Escritorio (SQLite)
-- Propósito: Definir la estructura de tablas, llaves primarias, llave foránea
--           y reglas de integridad referencial para la aplicación bancaria.
-- Nota de ejecución: La aplicación en Python (BaseDatos.crear_tablas) crea
--           estas mismas tablas automáticamente al iniciar si no existen,
--           activando PRAGMA foreign_keys = ON en cada conexión. Este archivo
--           sirve como referencia documental y script de inicialización manual.
-- ============================================================================

-- Activa la verificación de llaves foráneas en la sesión actual de SQLite.
-- En SQLite este ajuste es por conexión, por lo que debe ejecutarse al abrirla.
PRAGMA foreign_keys = ON;

-- Tabla principal de cuentas bancarias.
-- Almacena el identificador único de cada cuenta (numero), el nombre completo
-- del titular y el saldo disponible actual.
CREATE TABLE IF NOT EXISTS cuentas (
    numero TEXT PRIMARY KEY,
    titular TEXT NOT NULL,
    saldo REAL NOT NULL
);

-- Tabla de historial de movimientos (depósitos y retiros).
-- Guarda cada operación vinculada a una cuenta mediante numero_cuenta,
-- conservando el tipo de movimiento, el importe operado, el saldo resultante
-- tras la transacción y la marca de fecha y hora.
CREATE TABLE IF NOT EXISTS movimientos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    numero_cuenta TEXT NOT NULL,
    tipo TEXT NOT NULL,
    importe REAL NOT NULL,
    saldo REAL NOT NULL,
    fecha TEXT NOT NULL,
    FOREIGN KEY (numero_cuenta) REFERENCES cuentas(numero)
);
