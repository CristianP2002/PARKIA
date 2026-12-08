import flet as ft

COLOR_PRIMARIO = "#0F172A"
COLOR_SECUNDARIO = "#06B6D4"
COLOR_EXITO = "#10B981"
COLOR_ALERTA = "#EF4444"


def construir_vista_admin(page: ft.Page, ctrl, on_capacidad_cambiada_callback=None):
    tarifas = ctrl.tarifa_model.obtener_tarifa()
    txt_hora = ft.TextField(label="Valor Hora ($)", value=str(tarifas["hora"]), width=180, border_radius=10)
    txt_fraccion = ft.TextField(label="Valor Fracción 15m ($)", value=str(tarifas["fraccion"]), width=180, border_radius=10)
    lbl_msg_tarifa = ft.Text("", size=13, weight=ft.FontWeight.W_600)

    def guardar_tarifa(e):
        try:
            ctrl.tarifa_model.actualizar_tarifa(float(txt_hora.value), float(txt_fraccion.value))
            lbl_msg_tarifa.value = "Tarifas actualizadas correctamente."
            lbl_msg_tarifa.color = COLOR_EXITO
        except ValueError:
            lbl_msg_tarifa.value = "Ingresa valores numéricos válidos."
            lbl_msg_tarifa.color = COLOR_ALERTA
        page.update()

    txt_codigo = ft.TextField(
        label="Nuevo Código",
        hint_text="Ej: PROMO20",
        width=200,
        border_radius=10,
        capitalization=ft.TextCapitalization.CHARACTERS
    )
    txt_porcentaje = ft.TextField(label="Porcentaje (%)", width=150, border_radius=10)
    lbl_msg_cupon = ft.Text("", size=13, weight=ft.FontWeight.W_600)

    def crear_cupon(e):
        try:
            if not txt_codigo.value.strip():
                raise ValueError("Código vacío")
            ctrl.descuento_model.crear_codigo(txt_codigo.value, float(txt_porcentaje.value))
            lbl_msg_cupon.value = f"Cupón {txt_codigo.value.upper().strip()} ({txt_porcentaje.value}%) creado."
            lbl_msg_cupon.color = COLOR_EXITO
            txt_codigo.value = ""
            txt_porcentaje.value = ""
        except ValueError:
            lbl_msg_cupon.value = "Verifica el nombre del cupón y el porcentaje."
            lbl_msg_cupon.color = COLOR_ALERTA
        page.update()

    cupos_actuales = ctrl.obtener_estado_cupos()
    txt_capacidad = ft.TextField(
        label="Capacidad Total Cupos",
        value=str(cupos_actuales["capacidad"]),
        width=180,
        border_radius=10
    )
    lbl_msg_reporte = ft.Text("", size=13, weight=ft.FontWeight.W_600)

    def guardar_capacidad(e):
        try:
            ctrl.actualizar_capacidad(int(txt_capacidad.value))
            lbl_msg_reporte.value = "Capacidad máxima actualizada."
            lbl_msg_reporte.color = COLOR_EXITO
            if on_capacidad_cambiada_callback:
                on_capacidad_cambiada_callback()
        except ValueError:
            lbl_msg_reporte.value = "Ingresa un número entero válido."
            lbl_msg_reporte.color = COLOR_ALERTA
        page.update()

    def descargar_csv(e):
        ruta = ctrl.exportar_reporte_pagos()
        lbl_msg_reporte.value = f"Reporte CSV exportado: {ruta}"
        lbl_msg_reporte.color = "#0891B2"
        page.update()

    def crear_tarjeta(titulo: str, icono, controles: list):
        return ft.Container(
            content=ft.Column([
                ft.Row([
                    ft.Icon(icono, color=COLOR_SECUNDARIO, size=22),
                    ft.Text(titulo, size=17, weight=ft.FontWeight.BOLD, color=COLOR_PRIMARIO),
                ], spacing=8),
                *controles
            ], spacing=12),
            bgcolor=ft.colors.WHITE,
            padding=20,
            border_radius=14,
            border=ft.border.all(1, "#E2E8F0"),
            shadow=ft.BoxShadow(blur_radius=10, color="#0A0F172A", offset=ft.Offset(0, 3)),
        )

    card_tarifas = crear_tarjeta(
        "Configuración de Tarifas",
        ft.icons.MONETIZATION_ON_ROUNDED,
        [
            ft.Row([
                txt_hora,
                txt_fraccion,
                ft.ElevatedButton(
                    "Guardar Tarifas",
                    icon=ft.icons.SAVE_ROUNDED,
                    style=ft.ButtonStyle(bgcolor=COLOR_PRIMARIO, color=ft.colors.WHITE, padding=16, shape=ft.RoundedRectangleBorder(radius=10)),
                    on_click=guardar_tarifa
                )
            ], spacing=12, wrap=True),
            lbl_msg_tarifa
        ]
    )

    card_cupones = crear_tarjeta(
        "Generador de Códigos de Descuento",
        ft.icons.LOCAL_OFFER_ROUNDED,
        [
            ft.Row([
                txt_codigo,
                txt_porcentaje,
                ft.ElevatedButton(
                    "Crear Cupón",
                    icon=ft.icons.ADD_ROUNDED,
                    style=ft.ButtonStyle(bgcolor=COLOR_PRIMARIO, color=ft.colors.WHITE, padding=16, shape=ft.RoundedRectangleBorder(radius=10)),
                    on_click=crear_cupon
                )
            ], spacing=12, wrap=True),
            lbl_msg_cupon
        ]
    )

    card_aforo_reportes = crear_tarjeta(
        "Aforo y Reportes Financieros",
        ft.icons.ANALYTICS_ROUNDED,
        [
            ft.Row([
                txt_capacidad,
                ft.ElevatedButton(
                    "Actualizar Aforo",
                    icon=ft.icons.CHECK_ROUNDED,
                    style=ft.ButtonStyle(bgcolor=COLOR_PRIMARIO, color=ft.colors.WHITE, padding=16, shape=ft.RoundedRectangleBorder(radius=10)),
                    on_click=guardar_capacidad
                ),
                ft.ElevatedButton(
                    "Exportar Historial (CSV)",
                    icon=ft.icons.DOWNLOAD_ROUNDED,
                    style=ft.ButtonStyle(bgcolor=COLOR_EXITO, color=ft.colors.WHITE, padding=16, shape=ft.RoundedRectangleBorder(radius=10)),
                    on_click=descargar_csv
                ),
            ], spacing=12, wrap=True),
            lbl_msg_reporte
        ]
    )

    return ft.Column([
        ft.Text("Administración del Sistema", size=22, weight=ft.FontWeight.BOLD, color=COLOR_PRIMARIO),
        card_tarifas,
        card_cupones,
        card_aforo_reportes,
    ], spacing=16, scroll=ft.ScrollMode.AUTO)