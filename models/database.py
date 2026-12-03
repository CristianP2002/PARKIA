import sqlite3

class Database:
    def __init__(self, nombre_bd="parkia.db"):
        self.nombre_bd = nombre_bd
        self.crear_tablas()

    def conectar(self):
        return sqlite3.connect(self.nombre_bd, check_same_thread=False)

    def crear_tablas(self):
        with self.conectar() as conexion:
            conexion.execute("""
                CREATE TABLE IF NOT EXISTS tarifas (
                    id INTEGER PRIMARY KEY,
                    valor_hora REAL NOT NULL,
                    valor_fraccion REAL NOT NULL
                )
            """)
            conexion.execute("""
                INSERT OR IGNORE INTO tarifas (id, valor_hora, valor_fraccion) 
                VALUES (1, 4000, 1500)
            """)

            conexion.execute("""
                CREATE TABLE IF NOT EXISTS vehiculos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    placa TEXT NOT NULL,
                    tipo TEXT NOT NULL,
                    hora_entrada TEXT NOT NULL,
                    hora_salida TEXT,
                    estado TEXT DEFAULT 'ACTIVO'
                )
            """)

            conexion.execute("""
                CREATE TABLE IF NOT EXISTS descuentos (
                    codigo TEXT PRIMARY KEY,
                    porcentaje REAL NOT NULL,
                    activo INTEGER DEFAULT 1
                )
            """)

            conexion.execute("""
                CREATE TABLE IF NOT EXISTS pagos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    vehiculo_id INTEGER,
                    monto_bruto REAL,
                    descuento_aplicado REAL,
                    monto_final REAL,
                    metodo_pago TEXT,
                    fecha_pago TEXT
                )
            """)


            conexion.execute("""
                CREATE TABLE IF NOT EXISTS configuracion (
                    id INTEGER PRIMARY KEY,
                    capacidad_maxima INTEGER NOT NULL
                )
            """)
            conexion.execute("""
                INSERT OR IGNORE INTO configuracion (id, capacidad_maxima) 
                VALUES (1, 30)
            """)