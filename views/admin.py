import flet as ft

def construir_vista_admin(page: ft.Page, ctrl):
    tarifas = ctrl.tarifa_model.obtener_tarifa()
    txt_hora = ft.TextField(label="Valor Hora ($)", value=str(tarifas["hora"]), width=180)
    txt_fraccion = ft.TextField(label="Valor Fracción 15m ($)", value=str(tarifas["fraccion"]), width=180)
    lbl_msg_tarifa = ft.Text("", color=ft.colors.GREEN)

    def guardar_tarifa(e):
        try:
            ctrl.tarifa_model.actualizar_tarifa(float(txt_hora.value), float(txt_fraccion.value))
            lbl_msg_tarifa.value = "Tarifas actualizadas correctamente."
            lbl_msg_tarifa.color = ft.colors.GREEN
        except ValueError:
            lbl_msg_tarifa.value = "Ingresa valores numéricos válidos."
            lbl_msg_tarifa.color = ft.colors.RED
        page.update()

    txt_codigo = ft.TextField(label="Nuevo Código (Ej: PROMO20)", width=200)
    txt_porcentaje = ft.TextField(label="Porcentaje (%)", width=150)
    lbl_msg_cupon = ft.Text("", color=ft.colors.GREEN)

    def crear_cupon(e):
        try:
            if not txt_codigo.value.strip():
                raise ValueError("Código vacío")
            ctrl.descuento_model.crear_codigo(txt_codigo.value, float(txt_porcentaje.value))
            lbl_msg_cupon.value = f"Cupón {txt_codigo.value.upper().strip()} ({txt_porcentaje.value}%) creado."
            lbl_msg_cupon.color = ft.colors.GREEN
            txt_codigo.value = ""
            txt_porcentaje.value = ""
        except ValueError:
            lbl_msg_cupon.value = "Verifica el nombre del cupón y el porcentaje."
            lbl_msg_cupon.color = ft.colors.RED
        page.update()

    return ft.Column([
        ft.Text("Configuración de Tarifas", size=20, weight=ft.FontWeight.BOLD),
        ft.Row([txt_hora, txt_fraccion]),
        ft.ElevatedButton("Guardar Tarifas", on_click=guardar_tarifa),
        lbl_msg_tarifa,
        ft.Divider(),
        ft.Text("Generador de Códigos de Descuento", size=20, weight=ft.FontWeight.BOLD),
        ft.Row([txt_codigo, txt_porcentaje]),
        ft.ElevatedButton("Crear Código de Descuento", on_click=crear_cupon),
        lbl_msg_cupon
    ], spacing=12)