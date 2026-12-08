import flet as ft

COLOR_PRIMARIO = "#0F172A"
COLOR_SECUNDARIO = "#06B6D4"
COLOR_EXITO = "#10B981"
COLOR_ALERTA = "#EF4444"


def construir_vista_ingreso(page: ft.Page, ctrl, camara_ctrl, refrescar_callback):
    txt_placa = ft.TextField(
        label="Placa del Vehículo",
        hint_text="Ej: ABC123",
        width=260,
        border_radius=10,
        focused_border_color=COLOR_PRIMARIO,
        prefix_icon=ft.icons.PIN_ROUNDED,
        capitalization=ft.TextCapitalization.CHARACTERS,
    )
    dd_tipo = ft.Dropdown(
        label="Tipo de Vehículo",
        width=180,
        value="Carro",
        border_radius=10,
        focused_border_color=COLOR_PRIMARIO,
        options=[
            ft.dropdown.Option("Carro"),
            ft.dropdown.Option("Moto"),
        ]
    )
    txt_ip_camara = ft.TextField(
        label="URL Cámara Celular (IP Webcam)",
        value="http://192.168.140.20:8080/shot.jpg",
        expand=True,
        border_radius=10,
        focused_border_color=COLOR_SECUNDARIO,
        prefix_icon=ft.icons.VIDEOCAM_ROUNDED,
    )

    # Banner de notificaciones
    icono_estado = ft.Icon(ft.icons.INFO_OUTLINE_ROUNDED, color=COLOR_PRIMARIO, size=20)
    lbl_estado = ft.Text("Listo para registrar ingresos.", size=14, weight=ft.FontWeight.W_500, color=COLOR_PRIMARIO)
    banner_estado = ft.Container(
        content=ft.Row([icono_estado, lbl_estado], spacing=10),
        bgcolor="#E2E8F0",
        padding=ft.padding.symmetric(horizontal=16, vertical=12),
        border_radius=10,
    )

    def mostrar_notificacion(texto: str, tipo: str = "info"):
        lbl_estado.value = texto
        if tipo == "exito":
            banner_estado.bgcolor = "#DCFCE7"
            icono_estado.name = ft.icons.CHECK_CIRCLE_ROUNDED
            icono_estado.color = COLOR_EXITO
            lbl_estado.color = "#065F46"
        elif tipo == "error":
            banner_estado.bgcolor = "#FEE2E2"
            icono_estado.name = ft.icons.ERROR_ROUNDED
            icono_estado.color = COLOR_ALERTA
            lbl_estado.color = "#991B1B"
        elif tipo == "proceso":
            banner_estado.bgcolor = "#CFFAFE"
            icono_estado.name = ft.icons.SYNC_ROUNDED
            icono_estado.color = "#0891B2"
            lbl_estado.color = "#155E75"
        else:
            banner_estado.bgcolor = "#FEF3C7"
            icono_estado.name = ft.icons.WARNING_ROUNDED
            icono_estado.color = "#D97706"
            lbl_estado.color = "#92400E"

    # Badge de cupos disponibles
    cupos_init = ctrl.obtener_estado_cupos()
    lbl_cupos = ft.Text(
        f"{cupos_init['disponibles']} / {cupos_init['capacidad']} cupos libres",
        size=15,
        weight=ft.FontWeight.BOLD,
        color=COLOR_ALERTA if cupos_init["disponibles"] == 0 else COLOR_EXITO
    )
    badge_cupos = ft.Container(
        content=ft.Row(
            [
                ft.Icon(
                    ft.icons.LOCAL_PARKING_ROUNDED,
                    color=COLOR_ALERTA if cupos_init["disponibles"] == 0 else COLOR_EXITO,
                    size=20
                ),
                lbl_cupos,
            ],
            spacing=6
        ),
        bgcolor="#FEE2E2" if cupos_init["disponibles"] == 0 else "#DCFCE7",
        padding=ft.padding.symmetric(horizontal=14, vertical=8),
        border_radius=20,
    )

    def actualizar_contador_cupos():
        c = ctrl.obtener_estado_cupos()
        lleno = c["disponibles"] == 0
        lbl_cupos.value = f"{c['disponibles']} / {c['capacidad']} cupos libres"
        lbl_cupos.color = COLOR_ALERTA if lleno else COLOR_EXITO
        badge_cupos.bgcolor = "#FEE2E2" if lleno else "#DCFCE7"
        badge_cupos.content.controls[0].color = COLOR_ALERTA if lleno else COLOR_EXITO
        page.update()

    def registrar_click(e):
        ok, msg = ctrl.ingresar_vehiculo(txt_placa.value, dd_tipo.value)
        mostrar_notificacion(msg, "exito" if ok else "error")
        if ok:
            txt_placa.value = ""
            refrescar_callback()
            actualizar_contador_cupos()
        page.update()

    def escanear_camara_click(e):
        mostrar_notificacion("Capturando fotograma y analizando placa con OCR...", "proceso")
        page.update()

        exito, resultado = camara_ctrl.leer_placa_desde_celular(txt_ip_camara.value)
        if exito:
            txt_placa.value = resultado
            ok, msg = ctrl.ingresar_vehiculo(resultado, dd_tipo.value)
            mostrar_notificacion(f"Placa detectada: {resultado} — {msg}", "exito" if ok else "error")
            if ok:
                txt_placa.value = ""
                refrescar_callback()
                actualizar_contador_cupos()
        else:
            mostrar_notificacion(resultado, "aviso")
        page.update()

    # Tarjeta 1: Registro Manual
    card_manual = ft.Container(
        content=ft.Column([
            ft.Row([
                ft.Icon(ft.icons.EDIT_NOTE_ROUNDED, color=COLOR_PRIMARIO, size=22),
                ft.Text("Registro Manual", size=17, weight=ft.FontWeight.BOLD, color=COLOR_PRIMARIO),
            ], spacing=8),
            ft.Row([
                txt_placa,
                dd_tipo,
                ft.ElevatedButton(
                    "Registrar Ingreso",
                    icon=ft.icons.ADD_CIRCLE_OUTLINE_ROUNDED,
                    style=ft.ButtonStyle(
                        bgcolor=COLOR_PRIMARIO,
                        color=ft.colors.WHITE,
                        padding=ft.padding.symmetric(horizontal=20, vertical=18),
                        shape=ft.RoundedRectangleBorder(radius=10),
                    ),
                    on_click=registrar_click
                )
            ], spacing=14, wrap=True),
        ], spacing=14),
        bgcolor=ft.colors.WHITE,
        padding=22,
        border_radius=14,
        border=ft.border.all(1, "#E2E8F0"),
        shadow=ft.BoxShadow(blur_radius=10, color="#0A0F172A", offset=ft.Offset(0, 3)),
    )

    # Tarjeta 2: Escaneo Automático por Cámara
    card_camara = ft.Container(
        content=ft.Column([
            ft.Row([
                ft.Icon(ft.icons.DOCUMENT_SCANNER_ROUNDED, color=COLOR_SECUNDARIO, size=22),
                ft.Text("Ingreso Automático por Cámara (Visión OCR)", size=17, weight=ft.FontWeight.BOLD, color=COLOR_PRIMARIO),
            ], spacing=8),
            ft.Text(
                "Apunta la cámara del celular hacia la placa del vehículo y presiona escanear.",
                size=13,
                color="#64748B"
            ),
            ft.Row([
                txt_ip_camara,
                ft.ElevatedButton(
                    "Escanear Placa",
                    icon=ft.icons.CAMERA_ALT_ROUNDED,
                    style=ft.ButtonStyle(
                        bgcolor=COLOR_SECUNDARIO,
                        color=COLOR_PRIMARIO,
                        padding=ft.padding.symmetric(horizontal=22, vertical=18),
                        shape=ft.RoundedRectangleBorder(radius=10),
                    ),
                    on_click=escanear_camara_click
                )
            ], spacing=14),
        ], spacing=12),
        bgcolor=ft.colors.WHITE,
        padding=22,
        border_radius=14,
        border=ft.border.all(1.5, "#BAE6FD"),
        shadow=ft.BoxShadow(blur_radius=10, color="#0A0F172A", offset=ft.Offset(0, 3)),
    )

    return ft.Column([
        ft.Row(
            [
                ft.Text("Control de Acceso", size=22, weight=ft.FontWeight.BOLD, color=COLOR_PRIMARIO),
                badge_cupos,
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN
        ),
        card_manual,
        card_camara,
        banner_estado
    ], spacing=18, scroll=ft.ScrollMode.AUTO), actualizar_contador_cupos