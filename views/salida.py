import flet as ft

COLOR_PRIMARIO = "#0F172A"
COLOR_SECUNDARIO = "#06B6D4"
COLOR_EXITO = "#10B981"
COLOR_ALERTA = "#EF4444"


def construir_vista_salida(page: ft.Page, ctrl, on_vehiculo_salio_callback=None):
    lbl_contador_activos = ft.Text("0 vehículos estacionados", size=14, weight=ft.FontWeight.W_600, color="#64748B")

    tabla = ft.DataTable(
        heading_row_color="#F1F5F9",
        heading_row_height=48,
        data_row_min_height=54,
        column_spacing=36,
        columns=[
            ft.DataColumn(ft.Text("PLACA", weight=ft.FontWeight.BOLD, color=COLOR_PRIMARIO)),
            ft.DataColumn(ft.Text("VEHÍCULO", weight=ft.FontWeight.BOLD, color=COLOR_PRIMARIO)),
            ft.DataColumn(ft.Text("HORA DE INGRESO", weight=ft.FontWeight.BOLD, color=COLOR_PRIMARIO)),
            ft.DataColumn(ft.Text("ACCIÓN", weight=ft.FontWeight.BOLD, color=COLOR_PRIMARIO)),
        ],
        rows=[]
    )

    def abrir_modal_cobro(vehiculo):
        v_id, placa, tipo, entrada = vehiculo
        txt_cupon = ft.TextField(
            label="Código de Descuento",
            hint_text="Opcional",
            width=240,
            border_radius=10,
            capitalization=ft.TextCapitalization.CHARACTERS
        )
        dd_metodo = ft.Dropdown(
            label="Método de Pago",
            width=370,
            value="Efectivo",
            border_radius=10,
            options=[
                ft.dropdown.Option("Efectivo"),
                ft.dropdown.Option("QR Universal"),
                ft.dropdown.Option("Nequi"),
                ft.dropdown.Option("Daviplata"),
                ft.dropdown.Option("Tarjeta Débito/Crédito"),
                ft.dropdown.Option("Transferencia"),
            ]
        )

        txt_efectivo_recibido = ft.TextField(
            label="Dinero Recibido ($)",
            width=370,
            border_radius=10,
            prefix_icon=ft.icons.ATTACH_MONEY_ROUNDED,
            keyboard_type=ft.KeyboardType.NUMBER
        )
        lbl_devuelta = ft.Text("Cambio / Devuelta: $0", size=14, weight=ft.FontWeight.BOLD, color=COLOR_PRIMARIO)

        txt_referencia = ft.TextField(
            label="N° Comprobante / Aprobación (Opcional)",
            width=370,
            border_radius=10,
            visible=False
        )
        img_qr = ft.Image(visible=False, width=180, height=180)
        lbl_info_digital = ft.Text("", size=12, color="#475569", visible=False)
        lbl_resumen = ft.Text("", size=14, color="#1E293B")
        lbl_total_destacado = ft.Text("", size=20, weight=ft.FontWeight.W_800, color=COLOR_PRIMARIO)
        lbl_error_modal = ft.Text("", size=12, weight=ft.FontWeight.BOLD, color=COLOR_ALERTA)

        estado_cobro = {"datos": ctrl.preliquidar(entrada)}

        def calcular_cambio(e=None):
            total = estado_cobro["datos"]["total_final"]
            try:
                recibido = float(txt_efectivo_recibido.value) if txt_efectivo_recibido.value else 0.0
                cambio = recibido - total
                if cambio >= 0:
                    lbl_devuelta.value = f"Cambio / Devuelta: ${cambio:,.0f}"
                    lbl_devuelta.color = COLOR_EXITO
                else:
                    lbl_devuelta.value = f"Faltan: ${abs(cambio):,.0f}"
                    lbl_devuelta.color = COLOR_ALERTA
            except ValueError:
                lbl_devuelta.value = "Ingresa un monto numérico válido"
                lbl_devuelta.color = COLOR_ALERTA
            page.update()

        txt_efectivo_recibido.on_change = calcular_cambio

        def actualizar_calculo(e=None):
            datos = ctrl.preliquidar(entrada, txt_cupon.value)
            estado_cobro["datos"] = datos
            lbl_resumen.value = (
                f"Tiempo transcurrido: {datos['minutos']} min\n"
                f"Subtotal: ${datos['total_bruto']:,.0f}   |   "
                f"Descuento ({datos['porcentaje']}%): -${datos['descuento']:,.0f}"
            )
            lbl_total_destacado.value = f"TOTAL A PAGAR: ${datos['total_final']:,.0f}"

            metodo = dd_metodo.value
            es_efectivo = (metodo == "Efectivo")
            usa_qr = metodo in ["QR Universal", "Nequi", "Daviplata", "Transferencia"]

            txt_efectivo_recibido.visible = es_efectivo
            lbl_devuelta.visible = es_efectivo
            if es_efectivo:
                calcular_cambio()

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
            if on_vehiculo_salio_callback:
                on_vehiculo_salio_callback()
            page.update()

        tarjeta_resumen = ft.Container(
            content=ft.Column([lbl_resumen, ft.Divider(height=8), lbl_total_destacado], spacing=4),
            bgcolor="#F1F5F9",
            padding=14,
            border_radius=10,
            border=ft.border.all(1, "#CBD5E1"),
        )

        dialogo = ft.AlertDialog(
            shape=ft.RoundedRectangleBorder(radius=16),
            title=ft.Row([
                ft.Icon(ft.icons.RECEIPT_LONG_ROUNDED, color=COLOR_SECUNDARIO, size=26),
                ft.Text(f"Liquidar Placa {placa}", weight=ft.FontWeight.BOLD, color=COLOR_PRIMARIO)
            ]),
            content=ft.Column([
                tarjeta_resumen,
                ft.Row([
                    txt_cupon,
                    ft.ElevatedButton(
                        "Aplicar",
                        style=ft.ButtonStyle(bgcolor=COLOR_PRIMARIO, color=ft.colors.WHITE, shape=ft.RoundedRectangleBorder(radius=8)),
                        on_click=actualizar_calculo
                    )
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                dd_metodo,
                txt_efectivo_recibido,
                lbl_devuelta,
                ft.Container(content=img_qr, alignment=ft.alignment.center),
                lbl_info_digital,
                txt_referencia,
                lbl_error_modal
            ], tight=True, width=380, spacing=12, scroll=ft.ScrollMode.AUTO),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: setattr(dialogo, "open", False) or page.update()),
                ft.ElevatedButton(
                    "Confirmar Pago",
                    icon=ft.icons.CHECK_CIRCLE_ROUNDED,
                    style=ft.ButtonStyle(
                        bgcolor=COLOR_EXITO,
                        color=ft.colors.WHITE,
                        shape=ft.RoundedRectangleBorder(radius=10),
                    ),
                    on_click=confirmar_pago
                )
            ]
        )
        page.overlay.append(dialogo)
        dialogo.open = True
        page.update()

    def cargar_tabla():
        tabla.rows.clear()
        activos = ctrl.listar_vehiculos()
        lbl_contador_activos.value = f"{len(activos)} vehículo(s) estacionado(s)"
        for v in activos:
            badge_placa = ft.Container(
                content=ft.Text(v[1], weight=ft.FontWeight.W_800, color=COLOR_PRIMARIO, size=14),
                bgcolor="#FEF08A",
                padding=ft.padding.symmetric(horizontal=12, vertical=5),
                border_radius=6,
                border=ft.border.all(1.5, COLOR_PRIMARIO),
            )
            icono_tipo = ft.icons.DIRECTIONS_CAR_ROUNDED if v[2] == "Carro" else ft.icons.TWO_WHEELER_ROUNDED
            tabla.rows.append(
                ft.DataRow(cells=[
                    ft.DataCell(badge_placa),
                    ft.DataCell(ft.Row([ft.Icon(icono_tipo, size=18, color="#475569"), ft.Text(v[2])], spacing=6)),
                    ft.DataCell(ft.Text(v[3], color="#334155")),
                    ft.DataCell(
                        ft.ElevatedButton(
                            "Cobrar / Salir",
                            icon=ft.icons.PAYMENTS_ROUNDED,
                            style=ft.ButtonStyle(
                                bgcolor=COLOR_EXITO,
                                color=ft.colors.WHITE,
                                shape=ft.RoundedRectangleBorder(radius=8),
                            ),
                            on_click=lambda e, veh=v: abrir_modal_cobro(veh)
                        )
                    )
                ])
            )

    cargar_tabla()

    contenedor_tabla = ft.Container(
        content=tabla,
        bgcolor=ft.colors.WHITE,
        border_radius=14,
        border=ft.border.all(1, "#E2E8F0"),
        padding=10,
        shadow=ft.BoxShadow(blur_radius=10, color="#0A0F172A", offset=ft.Offset(0, 3)),
    )

    return ft.Column([
        ft.Row(
            [
                ft.Text("Vehículos Activos y Facturación", size=22, weight=ft.FontWeight.BOLD, color=COLOR_PRIMARIO),
                lbl_contador_activos,
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN
        ),
        contenedor_tabla
    ], spacing=16, scroll=ft.ScrollMode.AUTO), cargar_tabla