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
        value="http://192.168.140.20:8080/shot.jpg",
        width=340
    )
    lbl_estado = ft.Text("", color=ft.colors.GREEN)

    cupos_init = ctrl.obtener_estado_cupos()
    lbl_cupos = ft.Text(
        f"Cupos disponibles: {cupos_init['disponibles']} / {cupos_init['capacidad']}",
        size=16,
        weight=ft.FontWeight.BOLD,
        color=ft.colors.RED if cupos_init["disponibles"] == 0 else ft.colors.BLUE_700
    )

    def actualizar_contador_cupos():
        c = ctrl.obtener_estado_cupos()
        lbl_cupos.value = f"Cupos disponibles: {c['disponibles']} / {c['capacidad']}"
        lbl_cupos.color = ft.colors.RED if c["disponibles"] == 0 else ft.colors.BLUE_700

    def registrar_click(e):
        ok, msg = ctrl.ingresar_vehiculo(txt_placa.value, dd_tipo.value)
        lbl_estado.value = msg
        lbl_estado.color = ft.colors.GREEN if ok else ft.colors.RED
        if ok:
            txt_placa.value = ""
            refrescar_callback()
            actualizar_contador_cupos()
        page.update()

    def escanear_camara_click(e):
        lbl_estado.value = "Capturando foto y leyendo placa..."
        lbl_estado.color = ft.colors.BLUE
        page.update()

        exito, resultado = camara_ctrl.leer_placa_desde_celular(txt_ip_camara.value)
        if exito:
            txt_placa.value = resultado
            ok, msg = ctrl.ingresar_vehiculo(resultado, dd_tipo.value)
            lbl_estado.value = f"Escaneado: {resultado} — {msg}"
            lbl_estado.color = ft.colors.GREEN if ok else ft.colors.RED
            if ok:
                txt_placa.value = ""
                refrescar_callback()
                actualizar_contador_cupos()
        else:
            lbl_estado.value = resultado
            lbl_estado.color = ft.colors.ORANGE
        page.update()

    return ft.Column([
        ft.Text("Registro de Ingreso", size=22, weight=ft.FontWeight.BOLD),
        lbl_cupos,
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