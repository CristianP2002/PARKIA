from models.database import Database

class Descuento:
    def __init__(self):
        self.db = Database()

    def crear_codigo(self, codigo: str, porcentaje: float):
        with self.db.conectar() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO descuentos (codigo, porcentaje, activo) VALUES (?, ?, 1)",
                (codigo.upper().strip(), porcentaje)
            )

    def validar_codigo(self, codigo: str) -> float:
        with self.db.conectar() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT porcentaje FROM descuentos WHERE codigo = ? AND activo = 1",
                (codigo.upper().strip(),)
            )
            fila = cursor.fetchone()
            return fila[0] if fila else 0.0