import time
import flet as ft
from views.ingreso import construir_vista_ingreso
from views.salida import construir_vista_salida
from views.admin import construir_vista_admin

def iniciar_interfaz(page: ft.Page, ctrl, camara):
    page.title = "PARKIA - Sistema de Gestión de Parqueadero"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.window.width = 880
    page.window.height = 680

    vista_salida, refrescar_tabla = construir_vista_salida(page, ctrl)
    vista_ingreso = construir_vista_ingreso(page, ctrl, camara, refrescar_tabla)
    vista_admin = construir_vista_admin(page, ctrl)

    def intentar_salir(e):
        ok, mensaje = ctrl.verificar_y_cerrar_jornada()

        if not ok:
            # Muestra alerta bloqueando la salida si hay vehículos pendientes
            alerta = ft.AlertDialog(
                title=ft.Row([
                    ft.Icon(ft.icons.WARNING_AMBER_ROUNDED, color=ft.colors.RED, size=28),
                    ft.Text("Cierre Bloqueado", weight=ft.FontWeight.BOLD)
                ]),
                content=ft.Text(mensaje, size=15),
                actions=[
                    ft.ElevatedButton(
                        "Entendido, revisar salidas",
                        on_click=lambda ev: setattr(alerta, "open", False) or page.update()
                    )
                ]
            )
            page.overlay.append(alerta)
            alerta.open = True
            page.update()
        else:
            # Muestra confirmación con la ruta del Excel exportado y cierra la app
            dialogo_exito = ft.AlertDialog(
                title=ft.Row([
                    ft.Icon(ft.icons.CHECK_CIRCLE, color=ft.colors.GREEN, size=28),
                    ft.Text("Jornada Finalizada", weight=ft.FontWeight.BOLD)
                ]),
                content=ft.Text(f"{mensaje}\n\nLa aplicación se cerrará en 2 segundos...", size=14),
            )
            page.overlay.append(dialogo_exito)
            dialogo_exito.open = True
            page.update()

            time.sleep(2)
            page.window.prevent_close = False
            page.window.destroy()

    # Barra superior con el título y el botón de Cierre/Salir
    barra_superior = ft.Container(
        content=ft.Row(
            [
                ft.Row([
                    ft.Icon(ft.icons.LOCAL_PARKING, color=ft.colors.BLUE_700, size=30),
                    ft.Text("PARKIA v2.1", size=20, weight=ft.FontWeight.BOLD, color=ft.colors.BLUE_900),
                ]),
                ft.ElevatedButton(
                    "Cerrar Turno y Salir",
                    icon=ft.icons.EXIT_TO_APP,
                    bgcolor=ft.colors.RED_600,
                    color=ft.colors.WHITE,
                    on_click=intentar_salir
                )
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN
        ),
        padding=ft.padding.symmetric(horizontal=20, vertical=10),
        bgcolor=ft.colors.BLUE_50
    )

    tabs = ft.Tabs(
        selected_index=0,
        tabs=[
            ft.Tab(text="Ingreso Vehículos", icon=ft.icons.LOGIN, content=ft.Container(vista_ingreso, padding=20)),
            ft.Tab(text="Salida y Pagos", icon=ft.icons.PAYMENTS, content=ft.Container(vista_salida, padding=20)),
            ft.Tab(text="Tarifas y Descuentos", icon=ft.icons.SETTINGS, content=ft.Container(vista_admin, padding=20)),
        ],
        expand=1
    )

    # También intercepta si el usuario intenta cerrar con la 'X' de la ventana
    def manejar_cierre_ventana(e):
        if e.data == "close":
            intentar_salir(None)

    page.window.prevent_close = True
    page.window.on_event = manejar_cierre_ventana

    page.add(barra_superior, tabs)