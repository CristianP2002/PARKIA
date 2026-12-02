import flet as ft
from views.ingreso_view import construir_vista_ingreso
from views.salida_view import construir_vista_salida
from views.admin_view import construir_vista_admin

def iniciar_interfaz(page: ft.Page, ctrl, camara):
    page.title = "PARKIA - Sistema de Gestión de Parqueadero"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.window_width = 850
    page.window_height = 650

    vista_salida, refrescar_tabla = construir_vista_salida(page, ctrl)
    vista_ingreso = construir_vista_ingreso(page, ctrl, camara, refrescar_tabla)
    vista_admin = construir_vista_admin(page, ctrl)

    tabs = ft.Tabs(
        selected_index=0,
        tabs=[
            ft.Tab(text="Ingreso Vehículos", icon=ft.icons.LOGIN, content=ft.Container(vista_ingreso, padding=20)),
            ft.Tab(text="Salida y Pagos", icon=ft.icons.PAYMENTS, content=ft.Container(vista_salida, padding=20)),
            ft.Tab(text="Tarifas y Descuentos", icon=ft.icons.SETTINGS, content=ft.Container(vista_admin, padding=20)),
        ],
        expand=1
    )
    page.add(tabs)