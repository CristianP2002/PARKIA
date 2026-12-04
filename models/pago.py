import io
import csv
import base64
from datetime import datetime
import qrcode
from models.database import Database

class Pago:
    def __init__(self):
        self.db = Database()
        self._verificar_columna_referencia()

    def _verificar_columna_referencia(self):
        # Agrega la columna referencia si la base de datos ya existía previamente
        with self.db.conectar() as conn:
            cursor = conn.cursor()
            cursor.execute("PRAGMA table_info(pagos)")
            columnas = [col[1] for col in cursor.fetchall()]
            if "referencia" not in columnas:
                conn.execute("ALTER TABLE pagos ADD COLUMN referencia TEXT DEFAULT 'N/A'")

    def generar_qr_base64(self, placa: str, monto: float, metodo: str = "QR") -> str:
        ref_unica = f"PK-{datetime.now().strftime('%y%m%d%H%M%S')}"
        if metodo == "Nequi":
            datos_pago = f"NEQUI-PARKIA|CEL:3001234567|PLACA:{placa}|VALOR:{monto:.0f}|REF:{ref_unica}"
        elif metodo == "Daviplata":
            datos_pago = f"DAVIPLATA-PARKIA|CEL:3109876543|PLACA:{placa}|VALOR:{monto:.0f}|REF:{ref_unica}"
        elif metodo == "Transferencia":
            datos_pago = f"BANCOLOMBIA-AHORROS:123-456789-00|PLACA:{placa}|VALOR:{monto:.0f}|REF:{ref_unica}"
        else:
            datos_pago = f"PARKIA-PAY-QR|PLACA:{placa}|TOTAL:${monto:.0f}|REF:{ref_unica}"

        qr = qrcode.QRCode(version=1, box_size=8, border=2)
        qr.add_data(datos_pago)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")

        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        return base64.b64encode(buffer.getvalue()).decode("utf-8")

    def registrar_pago(self, vehiculo_id: int, bruto: float, descuento: float, final: float, metodo: str, referencia: str = "N/A"):
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ref_limpia = referencia.strip() if referencia and referencia.strip() else "N/A"
        with self.db.conectar() as conn:
            conn.execute("""
                INSERT INTO pagos (vehiculo_id, monto_bruto, descuento_aplicado, monto_final, metodo_pago, referencia, fecha_pago)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (vehiculo_id, bruto, descuento, final, metodo, ref_limpia, fecha))

    def obtener_historial_pagos(self):
        with self.db.conectar() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT p.id, v.placa, v.tipo, p.monto_bruto, p.descuento_aplicado, 
                       p.monto_final, p.metodo_pago, p.referencia, p.fecha_pago
                FROM pagos p
                JOIN vehiculos v ON p.vehiculo_id = v.id
                ORDER BY p.fecha_pago DESC
            """)
            return cursor.fetchall()

    def exportar_csv(self, ruta_archivo="reporte_pagos_parkia.csv") -> str:
        registros = self.obtener_historial_pagos()
        with open(ruta_archivo, mode="w", newline="", encoding="utf-8-sig") as archivo:
            escritor = csv.writer(archivo, delimiter=";")
            escritor.writerow([
                "ID Pago", "Placa", "Tipo", "Subtotal", "Descuento",
                "Total Pagado", "Método", "Referencia", "Fecha"
            ])
            escritor.writerows(registros)
        return ruta_archivo