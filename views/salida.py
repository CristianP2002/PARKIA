import flet as ft

def construir_vista_salida(page: ft.Page, ctrl):
    tabla = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("Placa")),
            ft.DataColumn(ft.Text("Tipo")),
            ft.DataColumn(ft.Text("Hora Entrada")),
            ft.DataColumn(ft.Text("Acción")),
        ],
        rows=[]
    )

    def abrir_modal_cobro(vehiculo):
        v_id, placa, tipo, entrada = vehiculo
        txt_cupon = ft.TextField(label="Código de Descuento (Opcional)", width=220)
        dd_metodo = ft.Dropdown(
            label="Método de Pago",
            width=220,
            value="Efectivo",
            options=[
                ft.dropdown.Option("Efectivo"),
                ft.dropdown.Option("Tarjeta"),
                ft.dropdown.Option("Transferencia"),
                ft.dropdown.Option("QR"),
            ]
        )
        img_qr = ft.Image(visible=False, width=180, height=180)
        lbl_resumen = ft.Text("", size=15)

        estado_cobro = {"datos": ctrl.preliquidar(entrada)}

        def actualizar_calculo(e=None):
            datos = ctrl.preliquidar(entrada, txt_cupon.value)
            estado_cobro["datos"] = datos
            lbl_resumen.value = (
                f"Tiempo: {datos['minutos']} min\n"
                f"Subtotal: ${datos['total_bruto']:,.0f}\n"
                f"Descuento ({datos['porcentaje']}%): -${datos['descuento']:,.0f}\n"
                f"TOTAL A PAGAR: ${datos['total_final']:,.0f}"
            )
            if dd_metodo.value == "QR":
                img_qr.src_base64 = ctrl.pago_model.generar_qr_base64(placa, datos["total_final"])
                img_qr.visible = True
            else:
                img_qr.visible = False
            page.update()

        dd_metodo.on_change = actualizar_calculo
        actualizar_calculo()

        def confirmar_pago(e):
            ctrl.procesar_pago(v_id, estado_cobro["datos"], dd_metodo.value)
            dialogo.open = False
            cargar_tabla()
            page.update()

        dialogo = ft.AlertDialog(
            title=ft.Text(f"Liquidar Vehículo: {placa}"),
            content=ft.Column([
                lbl_resumen,
                ft.Row([txt_cupon, ft.TextButton("Aplicar", on_click=actualizar_calculo)]),
                dd_metodo,
                img_qr
            ], tight=True, width=360),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: setattr(dialogo, "open", False) or page.update()),
                ft.ElevatedButton("Confirmar Pago", on_click=confirmar_pago)
            ]
        )
        page.overlay.append(dialogo)
        dialogo.open = True
        page.update()

    def cargar_tabla():
        tabla.rows.clear()
        for v in ctrl.listar_vehiculos():
            tabla.rows.append(
                ft.DataRow(cells=[
                    ft.DataCell(ft.Text(v[1], weight=ft.FontWeight.BOLD)),
                    ft.DataCell(ft.Text(v[2])),
                    ft.DataCell(ft.Text(v[3])),
                    ft.DataCell(ft.ElevatedButton("Cobrar / Salir", on_click=lambda e, veh=v: abrir_modal_cobro(veh)))
                ])
            )

    cargar_tabla()
    return ft.Column([
        ft.Text("Vehículos Activos y Facturación", size=22, weight=ft.FontWeight.BOLD),
        tabla
    ], scroll=ft.ScrollMode.AUTO), cargar_tabla