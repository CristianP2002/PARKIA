from models.vehiculo import Vehiculo
from models.tarifa import Tarifa
from models.descuento import Descuento
from models.pago import Pago
from datetime import datetime

class ParqueaderoController:
    def __init__(self):
        self.vehiculo_model = Vehiculo()
        self.tarifa_model = Tarifa()
        self.descuento_model = Descuento()
        self.pago_model = Pago()

    def obtener_estado_cupos(self):
        with self.vehiculo_model.db.conectar() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT capacidad_maxima FROM configuracion WHERE id = 1")
            capacidad = cursor.fetchone()[0]
        ocupados = len(self.listar_vehiculos())
        disponibles = max(0, capacidad - ocupados)
        return {"capacidad": capacidad, "ocupados": ocupados, "disponibles": disponibles}

    def actualizar_capacidad(self, nueva_capacidad: int):
        with self.vehiculo_model.db.conectar() as conn:
            conn.execute("UPDATE configuracion SET capacidad_maxima = ? WHERE id = 1", (nueva_capacidad,))

    
    def ingresar_vehiculo(self, placa: str, tipo: str):
        if not placa or not placa.strip():
            return False, "La placa no puede estar vacía."

        placa_limpia = placa.upper().strip()

        if self.vehiculo_model.existe_vehiculo_activo(placa_limpia):
            return False, f"El vehículo {placa_limpia} ya se encuentra dentro del parqueadero."

        cupos = self.obtener_estado_cupos()
        if cupos["disponibles"] <= 0:
            return False, "Parqueadero LLENO. No hay cupos disponibles."

        self.vehiculo_model.registrar_entrada(placa_limpia, tipo)
        return True, f"Vehículo {placa_limpia} ingresado correctamente."

    def exportar_reporte_pagos(self):
        return self.pago_model.exportar_csv()
    def listar_vehiculos(self):
        return self.vehiculo_model.obtener_activos()

    def preliquidar(self, hora_entrada: str, codigo_cupon: str = ""):
        calculo = self.vehiculo_model.calcular_cobro(hora_entrada)
        porcentaje = self.descuento_model.validar_codigo(codigo_cupon) if codigo_cupon else 0.0
        valor_descuento = calculo["total_bruto"] * (porcentaje / 100)
        total_final = max(0.0, calculo["total_bruto"] - valor_descuento)

        calculo["porcentaje"] = porcentaje
        calculo["descuento"] = valor_descuento
        calculo["total_final"] = total_final
        return calculo

    def procesar_pago(self, vehiculo_id: int, datos_cobro: dict, metodo: str, referencia: str = "N/A"):
        self.pago_model.registrar_pago(
            vehiculo_id,
            datos_cobro["total_bruto"],
            datos_cobro["descuento"],
            datos_cobro["total_final"],
            metodo,
            referencia
        )
        self.vehiculo_model.marcar_salida(vehiculo_id, datos_cobro["hora_salida"])


# Agrega este método dentro de la clase ParqueaderoController:
    def verificar_y_cerrar_jornada(self):
        activos = self.listar_vehiculos()
        if len(activos) > 0:
            placas = ", ".join([v[1] for v in activos])
            return False, f"No puedes salir: quedan {len(activos)} vehículo(s) sin pagar ({placas})."

        nombre_archivo = f"cierre_parkia_{datetime.now().strftime('%Y-%m-%d_%H-%M')}.csv"
        ruta = self.pago_model.exportar_csv(nombre_archivo)
        return True, f"Cierre exitoso. Reporte exportado en: {ruta}"        