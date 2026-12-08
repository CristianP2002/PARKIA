import time
import flet as ft
from views.ingreso import construir_vista_ingreso
from views.salida import construir_vista_salida
from views.admin import construir_vista_admin

# Paleta Oficial PARKIA
COLOR_PRIMARIO = "#0F172A"     # Azul Medianoche
COLOR_SECUNDARIO = "#06B6D4"   # Cian Tecnológico
COLOR_EXITO = "#10B981"        # Verde Esmeralda
COLOR_FONDO = "#F8FAFC"        # Gris Hielo
COLOR_ALERTA = "#EF4444"       # Rojo Coral


def iniciar_interfaz(page: ft.Page, ctrl, camara):
    page.title = "PARKIA — Sistema Inteligente de Parqueadero"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = COLOR_FONDO
    page.padding = 0
    page.theme = ft.Theme(
        color_scheme_seed=COLOR_PRIMARIO,
        use_material3=True,
    )
    page.window.width = 960
    page.window.height = 720

    # Callback compartido para actualizar cupos cuando un vehículo sale y paga
    callbacks_refresco = {"actualizar_cupos": lambda: None}

    vista_salida, refrescar_tabla = construir_vista_salida(
        page, ctrl, lambda: callbacks_refresco["actualizar_cupos"]()
    )
    vista_ingreso, actualizar_cupos = construir_vista_ingreso(
        page, ctrl, camara, refrescar_tabla
    )
    callbacks_refresco["actualizar_cupos"] = actualizar_cupos

    vista_admin = construir_vista_admin(page, ctrl, actualizar_cupos)

    def intentar_salir(e):
        ok, mensaje = ctrl.verificar_y_cerrar_jornada()

        if not ok:
            alerta = ft.AlertDialog(
                shape=ft.RoundedRectangleBorder(radius=14),
                title=ft.Row([
                    ft.Icon(ft.icons.WARNING_AMBER_ROUNDED, color=COLOR_ALERTA, size=28),
                    ft.Text("Cierre de Turno Bloqueado", weight=ft.FontWeight.BOLD, color=COLOR_PRIMARIO)
                ]),
                content=ft.Text(mensaje, size=15, color="#334155"),
                actions=[
                    ft.ElevatedButton(
                        "Entendido, revisar salidas",
                        bgcolor=COLOR_PRIMARIO,
                        color=ft.colors.WHITE,
                        on_click=lambda ev: setattr(alerta, "open", False) or page.update()
                    )
                ]
            )
            page.overlay.append(alerta)
            alerta.open = True
            page.update()
        else:
            dialogo_exito = ft.AlertDialog(
                shape=ft.RoundedRectangleBorder(radius=14),
                title=ft.Row([
                    ft.Icon(ft.icons.CHECK_CIRCLE_ROUNDED, color=COLOR_EXITO, size=28),
                    ft.Text("Jornada Finalizada", weight=ft.FontWeight.BOLD, color=COLOR_PRIMARIO)
                ]),
                content=ft.Text(f"{mensaje}\n\nCerrando sistema en 2 segundos...", size=14, color="#334155"),
            )
            page.overlay.append(dialogo_exito)
            dialogo_exito.open = True
            page.update()

            time.sleep(2)
            page.window.prevent_close = False
            page.window.destroy()

    # Encabezado corporativo PARKIA
    barra_superior = ft.Container(
        content=ft.Row(
            [
                ft.Row(
                    [
                        ft.Container(
                            content=ft.Icon(ft.icons.DIRECTIONS_CAR_FILLED_ROUNDED, color=COLOR_SECUNDARIO, size=26),
                            bgcolor="#1E293B",
                            padding=10,
                            border_radius=12,
                            border=ft.border.all(1.5, COLOR_SECUNDARIO),
                        ),
                        ft.Column(
                            [
                                ft.Row(
                                    [
                                        ft.Text("PARKIA", size=22, weight=ft.FontWeight.W_800, color=ft.colors.WHITE),
                                        ft.Container(
                                            content=ft.Text("v2.1", size=11, weight=ft.FontWeight.BOLD, color=COLOR_PRIMARIO),
                                            bgcolor=COLOR_SECUNDARIO,
                                            padding=ft.padding.symmetric(horizontal=8, vertical=2),
                                            border_radius=20,
                                        )
                                    ],
                                    spacing=8,
                                    vertical_alignment=ft.CrossAxisAlignment.CENTER
                                ),
                                ft.Text("Control Inteligente de Parqueadero & Visión OCR", size=12, color="#94A3B8"),
                            ],
                            spacing=1
                        )
                    ],
                    spacing=14
                ),
                ft.ElevatedButton(
                    "Cerrar Turno y Salir",
                    icon=ft.icons.LOGOUT_ROUNDED,
                    style=ft.ButtonStyle(
                        bgcolor=COLOR_ALERTA,
                        color=ft.colors.WHITE,
                        padding=ft.padding.symmetric(horizontal=18, vertical=14),
                        shape=ft.RoundedRectangleBorder(radius=10),
                    ),
                    on_click=intentar_salir
                )
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN
        ),
        padding=ft.padding.symmetric(horizontal=28, vertical=16),
        bgcolor=COLOR_PRIMARIO,
    )

    tabs = ft.Tabs(
        selected_index=0,
        animation_duration=250,
        indicator_color=COLOR_SECUNDARIO,
        label_color=COLOR_PRIMARIO,
        unselected_label_color="#64748B",
        tabs=[
            ft.Tab(
                text="Ingreso de Vehículos",
                icon=ft.icons.LOGIN_ROUNDED,
                content=ft.Container(vista_ingreso, padding=24)
            ),
            ft.Tab(
                text="Salida y Facturación",
                icon=ft.icons.POINT_OF_SALE_ROUNDED,
                content=ft.Container(vista_salida, padding=24)
            ),
            ft.Tab(
                text="Administración y Tarifas",
                icon=ft.icons.TUNE_ROUNDED,
                content=ft.Container(vista_admin, padding=24)
            ),
        ],
        expand=1
    )

    def manejar_cierre_ventana(e):
        if e.data == "close":
            intentar_salir(None)

    page.window.prevent_close = True
    page.window.on_event = manejar_cierre_ventana

    page.add(barra_superior, tabs)