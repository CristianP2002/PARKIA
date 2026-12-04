import io
import base64
from datetime import datetime
import qrcode
from models.database import Database
import csv


class Pago:
    def __init__(self):
        self.db = Database()

    def generar_qr_base64(self, placa: str, monto: float) -> str:
        datos_pago = f"PARKIA-PAY|PLACA:{placa}|TOTAL:${monto:.2f}|REF:{datetime.now().strftime('%H%M%S')}"
        qr = qrcode.make(datos_pago)
        buffer = io.BytesIO()
        qr.save(buffer, format="PNG")
        return base64.b64encode(buffer.getvalue()).decode("utf-8")

    def registrar_pago(self, vehiculo_id: int, bruto: float, descuento: float, final: float, metodo: str):
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self.db.conectar() as conn:
            conn.execute("""
                INSERT INTO pagos (vehiculo_id, monto_bruto, descuento_aplicado, monto_final, metodo_pago, fecha_pago)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (vehiculo_id, bruto, descuento, final, metodo, fecha))


    def obtener_historial_pagos(self):
        with self.db.conectar() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT p.id, v.placa, v.tipo, p.monto_bruto, p.descuento_aplicado, 
                       p.monto_final, p.metodo_pago, p.fecha_pago
                FROM pagos p
                JOIN vehiculos v ON p.vehiculo_id = v.id
                ORDER BY p.fecha_pago DESC
            """)
            return cursor.fetchall()

    def exportar_csv(self, ruta_archivo="reporte_pagos_parkia.csv") -> str:
        registros = self.obtener_historial_pagos()
        with open(ruta_archivo, mode="w", newline="", encoding="utf-8-sig") as archivo:
            escritor = csv.writer(archivo, delimiter=";")
            escritor.writerow(["ID Pago", "Placa", "Tipo", "Subtotal", "Descuento", "Total Pagado", "Método", "Fecha"])
            escritor.writerows(registros)
        return ruta_archivo