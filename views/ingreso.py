import flet as ft

def construir_vista_ingreso(page: ft.Page, ctrl, camara_ctrl, refrescar_callback):
    txt_placa = ft.TextField(label="Placa del Vehículo (Ej: ABC123)", width=280)
    dd_tipo = ft.Dropdown(
        label="Tipo",
        width=150,
        value="Carro",
        options=[ft.dropdown.Option("Carro"), ft.dropdown.Option("Moto")]
    )
    txt_ip_camara = ft.TextField(
        label="URL Cámara Celular (IP Webcam)",
        value="http://192.168.1.10:8080/video",
        width=320
    )
    lbl_estado = ft.Text("", color=ft.colors.GREEN)

    def registrar_click(e):
        ok, msg = ctrl.ingresar_vehiculo(txt_placa.value, dd_tipo.value)
        lbl_estado.value = msg
        lbl_estado.color = ft.colors.GREEN if ok else ft.colors.RED
        if ok:
            txt_placa.value = ""
            refrescar_callback()
        page.update()

    def escanear_camara_click(e):
        lbl_estado.value = "Leyendo placa desde cámara..."
        lbl_estado.color = ft.colors.BLUE
        page.update()
        
        placa_detectada = camara_ctrl.leer_placa_desde_celular(txt_ip_camara.value)
        if placa_detectada:
            txt_placa.value = placa_detectada
            ctrl.ingresar_vehiculo(placa_detectada, dd_tipo.value)
            lbl_estado.value = f"Placa {placa_detectada} detectada y guardada automáticamente."
            lbl_estado.color = ft.colors.GREEN
            refrescar_callback()
        else:
            lbl_estado.value = "No se detectó placa válida. Intenta acercar la cámara."
            lbl_estado.color = ft.colors.ORANGE
        page.update()

    return ft.Column([
        ft.Text("Registro de Ingreso", size=22, weight=ft.FontWeight.BOLD),
        ft.Row([txt_placa, dd_tipo]),
        ft.ElevatedButton("Registrar Ingreso Manual", icon=ft.icons.DIRECTIONS_CAR, on_click=registrar_click),
        ft.Divider(),
        ft.Text("Ingreso Automático por Cámara", size=16, weight=ft.FontWeight.W_600),
        ft.Row([
            txt_ip_camara,
            ft.ElevatedButton("Escanear Placa", icon=ft.icons.CAMERA_ALT, on_click=escanear_camara_click)
        ]),
        lbl_estado
    ], spacing=15)