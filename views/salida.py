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
        txt_cupon = ft.TextField(label="Código de Descuento (Opcional)", width=230)
        dd_metodo = ft.Dropdown(
            label="Método de Pago",
            width=360,
            value="Efectivo",
            options=[
                ft.dropdown.Option("Efectivo"),
                ft.dropdown.Option("QR Universal"),
                ft.dropdown.Option("Nequi"),
                ft.dropdown.Option("Daviplata"),
                ft.dropdown.Option("Tarjeta Débito/Crédito"),
                ft.dropdown.Option("Transferencia"),
            ]
        )

        # Controles dinámicos según el método seleccionado
        txt_efectivo_recibido = ft.TextField(
            label="Dinero Recibido ($)",
            width=360,
            keyboard_type=ft.KeyboardType.NUMBER
        )
        lbl_devuelta = ft.Text("Cambio / Devuelta: $0", size=14, weight=ft.FontWeight.BOLD, color=ft.colors.BLUE_700)

        txt_referencia = ft.TextField(
            label="N° Comprobante / Aprobación (Opcional)",
            width=360,
            visible=False
        )
        img_qr = ft.Image(visible=False, width=180, height=180)
        lbl_info_digital = ft.Text("", size=12, color=ft.colors.GREY_700, visible=False)
        lbl_resumen = ft.Text("", size=15)
        lbl_error_modal = ft.Text("", size=12, color=ft.colors.RED)

        estado_cobro = {"datos": ctrl.preliquidar(entrada)}

        def calcular_cambio(e=None):
            total = estado_cobro["datos"]["total_final"]
            try:
                recibido = float(txt_efectivo_recibido.value) if txt_efectivo_recibido.value else 0.0
                cambio = recibido - total
                if cambio >= 0:
                    lbl_devuelta.value = f"Cambio / Devuelta: ${cambio:,.0f}"
                    lbl_devuelta.color = ft.colors.GREEN_700
                else:
                    lbl_devuelta.value = f"Faltan: ${abs(cambio):,.0f}"
                    lbl_devuelta.color = ft.colors.RED
            except ValueError:
                lbl_devuelta.value = "Ingresa un monto numérico válido"
                lbl_devuelta.color = ft.colors.RED
            page.update()

        txt_efectivo_recibido.on_change = calcular_cambio

        def actualizar_calculo(e=None):
            datos = ctrl.preliquidar(entrada, txt_cupon.value)
            estado_cobro["datos"] = datos
            lbl_resumen.value = (
                f"Tiempo: {datos['minutos']} min\n"
                f"Subtotal: ${datos['total_bruto']:,.0f}\n"
                f"Descuento ({datos['porcentaje']}%): -${datos['descuento']:,.0f}\n"
                f"TOTAL A PAGAR: ${datos['total_final']:,.0f}"
            )

            metodo = dd_metodo.value
            es_efectivo = (metodo == "Efectivo")
            usa_qr = metodo in ["QR Universal", "Nequi", "Daviplata", "Transferencia"]

            # Mostrar/ocultar controles de efectivo
            txt_efectivo_recibido.visible = es_efectivo
            lbl_devuelta.visible = es_efectivo
            if es_efectivo:
                calcular_cambio()

            # Mostrar/ocultar referencia y QR
            txt_referencia.visible = not es_efectivo
            if usa_qr:
                img_qr.src_base64 = ctrl.pago_model.generar_qr_base64(placa, datos["total_final"], metodo)
                img_qr.visible = True
                lbl_info_digital.visible = True
                if metodo == "Nequi":
                    lbl_info_digital.value = "Escanea con Nequi o envía al 300 123 4567"
                elif metodo == "Daviplata":
                    lbl_info_digital.value = "Escanea con Daviplata o envía al 310 987 6543"
                elif metodo == "Transferencia":
                    lbl_info_digital.value = "Bancolombia Ahorros: 123-456789-00"
                else:
                    lbl_info_digital.value = "Escanea el código QR desde tu app bancaria"
            else:
                img_qr.visible = False
                lbl_info_digital.visible = (metodo == "Tarjeta Débito/Crédito")
                if metodo == "Tarjeta Débito/Crédito":
                    lbl_info_digital.value = "Procesa el cobro en el datáfono e ingresa el N° de aprobación."

            page.update()

        dd_metodo.on_change = actualizar_calculo
        actualizar_calculo()

        def confirmar_pago(e):
            total = estado_cobro["datos"]["total_final"]
            metodo = dd_metodo.value

            if metodo == "Efectivo" and txt_efectivo_recibido.value:
                try:
                    recibido = float(txt_efectivo_recibido.value)
                    if recibido < total:
                        lbl_error_modal.value = "El dinero recibido es menor al total a pagar."
                        page.update()
                        return
                    referencia = f"Efectivo: ${recibido:,.0f} | Cambio: ${(recibido - total):,.0f}"
                except ValueError:
                    lbl_error_modal.value = "Monto recibido inválido."
                    page.update()
                    return
            elif metodo == "Efectivo":
                referencia = "Pago exacto en efectivo"
            else:
                referencia = txt_referencia.value if txt_referencia.value.strip() else f"Pago {metodo}"

            ctrl.procesar_pago(v_id, estado_cobro["datos"], metodo, referencia)
            dialogo.open = False
            cargar_tabla()
            page.update()

        dialogo = ft.AlertDialog(
            title=ft.Text(f"Liquidar Vehículo: {placa}"),
            content=ft.Column([
                lbl_resumen,
                ft.Row([txt_cupon, ft.TextButton("Aplicar", on_click=actualizar_calculo)]),
                dd_metodo,
                txt_efectivo_recibido,
                lbl_devuelta,
                ft.Container(content=img_qr, alignment=ft.alignment.center),
                lbl_info_digital,
                txt_referencia,
                lbl_error_modal
            ], tight=True, width=370, scroll=ft.ScrollMode.AUTO),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: setattr(dialogo, "open", False) or page.update()),
                ft.ElevatedButton("Confirmar Pago", icon=ft.icons.CHECK_CIRCLE, on_click=confirmar_pago)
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