from venta_puente import destino_venta, enviar_impresion, importe_venta

from Cotizacion.calculadora_precios import (
    CalculadoraPrecios
)

from Interfaz.ventana_cotizacion import (
    VentanaCotizacion
)

from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QComboBox,
    QPushButton,
    QSpinBox,
    QFrame,
    QMessageBox
)

from PySide6.QtPrintSupport import (
    QPrinter,
    QPrinterInfo,
    QPrintDialog,
    QAbstractPrintDialog
)

from Impresion.gestor_impresoras import (
    GestorImpresoras
)


class VentanaImpresion(QDialog):

    def __init__(
        self,
        gestor_imagenes,
        distribucion,
        hoja_actual,
        parent=None
    ):

        super().__init__(parent)

        self.gestor_imagenes = gestor_imagenes
        self.distribucion = distribucion
        self.hoja_actual = hoja_actual

        self.gestor = GestorImpresoras()
        self.impresora = None

        self.setWindowTitle(
            "TIGRE PRINT - Configuración de impresión"
        )

        self.resize(700, 600)

        self.crear_interfaz()
        self.aplicar_estilos()
        self.actualizar_impresoras()


    def calcular_cotizacion(self):

        hojas = self.obtener_hojas()

        if not hojas:

            QMessageBox.warning(
                self,
                "Documento vacio",
                "No hay hojas para cotizar."
            )

            return

        copias = self.spin_copias.value()

        blanco_negro = (
            self.combo_color.currentText()
            == "Blanco y negro"
        )

        self.btn_cotizar.setEnabled(
            False
        )

        self.btn_cotizar.setText(
            "Analizando consumo de tinta..."
        )

        try:

            resultado = self.cotizar_hojas(hojas, copias, blanco_negro)

            ventana = VentanaCotizacion(
                resultado,
                self
            )

            ventana.exec()

        except Exception as error:

            QMessageBox.critical(
                self,
                "Error de cotizacion",
                str(error)
            )

        finally:

            self.btn_cotizar.setEnabled(
                True
            )

            self.btn_cotizar.setText(
                "Analizar tinta y calcular precio"
            )

    # ==========================================
    # INTERFAZ
    # ==========================================

    def crear_interfaz(self):

        layout = QVBoxLayout(self)

        layout.setContentsMargins(
            25, 25, 25, 25
        )

        layout.setSpacing(12)

        titulo = QLabel(
            "CONFIGURACIÓN DE IMPRESIÓN"
        )

        titulo.setObjectName("titulo")

        layout.addWidget(titulo)

        layout.addWidget(
            QLabel("Impresora disponible:")
        )

        fila = QHBoxLayout()

        self.combo_impresoras = QComboBox()

        self.combo_impresoras.currentTextChanged.connect(
            self.cambiar_impresora
        )

        self.btn_actualizar = QPushButton(
            "Actualizar"
        )

        self.btn_actualizar.clicked.connect(
            self.actualizar_impresoras
        )

        fila.addWidget(
            self.combo_impresoras, 1
        )

        fila.addWidget(
            self.btn_actualizar
        )

        layout.addLayout(fila)

        self.lbl_impresoras = QLabel()

        layout.addWidget(
            self.lbl_impresoras
        )

        # Cantidad de copias

        layout.addWidget(
            QLabel("Cantidad de copias:")
        )

        self.spin_copias = QSpinBox()

        self.spin_copias.setRange(1, 999)

        self.spin_copias.valueChanged.connect(
            self.actualizar_resumen
        )

        layout.addWidget(self.spin_copias)

        # Modo de color

        layout.addWidget(
            QLabel("Modo de impresión:")
        )

        self.combo_color = QComboBox()

        self.combo_color.addItems([
            "Color",
            "Blanco y negro"
        ])

        layout.addWidget(self.combo_color)

        # Selección de páginas

        layout.addWidget(
            QLabel("Páginas a imprimir:")
        )

        self.combo_paginas = QComboBox()

        self.combo_paginas.addItems([
            "Todas las hojas",
            "Hoja actual"
        ])

        self.combo_paginas.currentIndexChanged.connect(
            self.actualizar_resumen
        )

        layout.addWidget(
            self.combo_paginas
        )

        # Preferencias del fabricante

        self.btn_preferencias = QPushButton(
            "Preferencias de la impresora"
        )

        self.btn_preferencias.clicked.connect(
            self.configurar_impresora
        )

        layout.addWidget(
            self.btn_preferencias
        )

        # ======================================
        # RESUMEN
        # ======================================

        panel = QFrame()

        panel.setObjectName("panel")

        resumen = QVBoxLayout(panel)

        titulo_resumen = QLabel(
            "RESUMEN DE IMPRESIÓN"
        )

        titulo_resumen.setObjectName(
            "subtitulo"
        )

        resumen.addWidget(titulo_resumen)

        self.lbl_papel = QLabel()
        self.lbl_hojas = QLabel()
        self.lbl_copias = QLabel()
        self.lbl_total = QLabel()

        self.lbl_total.setObjectName(
            "total"
        )

        resumen.addWidget(self.lbl_papel)
        resumen.addWidget(self.lbl_hojas)
        resumen.addWidget(self.lbl_copias)
        resumen.addWidget(self.lbl_total)

        layout.addWidget(panel)

        self.btn_cotizar = QPushButton(
            "Analizar tinta y calcular precio"
        )

        self.btn_cotizar.clicked.connect(
            self.calcular_cotizacion
        )

        layout.addWidget(
            self.btn_cotizar
        )

        layout.addStretch()

        # ======================================
        # BOTONES
        # ======================================

        botones = QHBoxLayout()

        self.btn_imprimir = QPushButton(
            "Enviar a imprimir"
        )

        self.btn_imprimir.setObjectName(
            "principal"
        )

        self.btn_imprimir.clicked.connect(
            self.imprimir_documento
        )

        self.btn_cancelar = QPushButton(
            "Cancelar"
        )

        self.btn_cancelar.clicked.connect(
            self.reject
        )

        botones.addWidget(
            self.btn_cancelar
        )

        botones.addWidget(
            self.btn_imprimir, 1
        )

        layout.addLayout(botones)

    # ==========================================
    # DETECTAR IMPRESORAS
    # ==========================================

    def actualizar_impresoras(self):

        anterior = (
            self.combo_impresoras.currentText()
        )

        impresoras = (
            self.gestor.obtener_impresoras()
        )

        predeterminada = (
            self.gestor.obtener_predeterminada()
        )

        self.combo_impresoras.blockSignals(True)

        self.combo_impresoras.clear()

        self.combo_impresoras.addItems(
            impresoras
        )

        if anterior in impresoras:

            self.combo_impresoras.setCurrentText(
                anterior
            )

        elif predeterminada in impresoras:

            self.combo_impresoras.setCurrentText(
                predeterminada
            )

        self.combo_impresoras.blockSignals(False)

        self.lbl_impresoras.setText(
            f"Impresoras detectadas: {len(impresoras)}"
        )

        self.cambiar_impresora(
            self.combo_impresoras.currentText()
        )

    # ==========================================
    # CAMBIAR IMPRESORA
    # ==========================================

    def cambiar_impresora(self, nombre):

        self.impresora = None

        self.combo_color.clear()

        if nombre:

            informacion = QPrinterInfo.printerInfo(
                nombre
            )

            modos = (
                informacion.supportedColorModes()
            )

            if QPrinter.ColorMode.Color in modos:

                self.combo_color.addItem(
                    "Color"
                )

            if QPrinter.ColorMode.GrayScale in modos:

                self.combo_color.addItem(
                    "Blanco y negro"
                )

            if self.combo_color.count() == 0:

                self.combo_color.addItems([
                    "Color",
                    "Blanco y negro"
                ])

        self.btn_preferencias.setEnabled(
            bool(nombre)
        )

        self.actualizar_resumen()

    # ==========================================
    # OBTENER HOJAS
    # ==========================================

    def obtener_hojas(self):

        if self.combo_paginas.currentIndex() == 0:

            return (
                self.distribucion.hojas_con_imagenes()
            )

        hoja = self.distribucion.obtener_hoja(
            self.hoja_actual
        )

        if hoja is not None and hoja.imagenes:

            return [hoja]

        return []

    # ==========================================
    # RESUMEN DE IMPRESIÓN
    # ==========================================

    def actualizar_resumen(self, *args):

        hojas = len(
            self.obtener_hojas()
        )

        copias = self.spin_copias.value()

        configuracion = (
            self.distribucion.configuracion
        )

        ancho, alto = configuracion.dimensiones()

        self.lbl_papel.setText(
            f"Papel: {configuracion.papel} "
            f"({ancho / 10:.2f} × "
            f"{alto / 10:.2f} cm)"
        )

        self.lbl_hojas.setText(
            f"Hojas del documento: {hojas}"
        )

        self.lbl_copias.setText(
            f"Cantidad de copias: {copias}"
        )

        self.lbl_total.setText(
            f"TOTAL DE HOJAS: {hojas * copias}"
        )

        self.btn_imprimir.setEnabled(
            hojas > 0
            and
            bool(
                self.combo_impresoras.currentText()
            )
        )

    # ==========================================
    # PREFERENCIAS DE LA IMPRESORA
    # ==========================================

    def configurar_impresora(self):

        try:

            nombre = (
                self.combo_impresoras.currentText()
            )

            impresora = self.gestor.crear_impresora(
                nombre,
                self.distribucion.configuracion
            )

            impresora.setCopyCount(
                self.spin_copias.value()
            )

            if self.combo_color.currentText() == "Color":

                impresora.setColorMode(
                    QPrinter.ColorMode.Color
                )

            else:

                impresora.setColorMode(
                    QPrinter.ColorMode.GrayScale
                )

            dialogo = QPrintDialog(
                impresora,
                self
            )

            dialogo.setOption(
                QAbstractPrintDialog.PrintDialogOption.PrintPageRange,
                False
            )

            dialogo.setOption(
                QAbstractPrintDialog.PrintDialogOption.PrintSelection,
                False
            )

            dialogo.setOption(
                QAbstractPrintDialog.PrintDialogOption.PrintCurrentPage,
                False
            )

            if dialogo.exec() != (
                QDialog.DialogCode.Accepted
            ):

                return

            nombre = impresora.printerName()

            if self.combo_impresoras.findText(nombre) == -1:

                self.combo_impresoras.addItem(nombre)

            self.combo_impresoras.setCurrentText(
                nombre
            )

            self.impresora = impresora

            self.spin_copias.setValue(
                impresora.copyCount()
            )

            modo = (
                "Color"
                if impresora.colorMode() ==
                QPrinter.ColorMode.Color
                else "Blanco y negro"
            )

            if self.combo_color.findText(modo) != -1:

                self.combo_color.setCurrentText(
                    modo
                )

            QMessageBox.information(
                self,
                "Preferencias guardadas",
                "Configuración aplicada.\n"
                "Todavía no se ha enviado la impresión."
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Error de configuración",
                str(error)
            )

    # ==========================================
    # IMPRIMIR DOCUMENTO
    # ==========================================

    def cotizar_hojas(self, hojas, copias, blanco_negro):
        return CalculadoraPrecios().calcular_pedido(
            hojas=hojas, gestor_imagenes=self.gestor_imagenes,
            distribucion=self.distribucion, copias=copias, blanco_negro=blanco_negro,
        )

    def imprimir_documento(self):

        hojas = self.obtener_hojas()

        if not hojas:

            QMessageBox.warning(
                self,
                "Documento vacío",
                "No hay imágenes para imprimir."
            )

            return

        nombre = (
            self.combo_impresoras.currentText()
        )

        copias = self.spin_copias.value()

        total = len(hojas) * copias

        destino = destino_venta()
        importe = ""
        modo = self.combo_color.currentText()
        if destino is not None:
            try:
                if not destino.is_dir():
                    raise ValueError("Vuelve a abrir Tigre Print desde el punto de venta.")
                centavos = importe_venta(self.cotizar_hojas(hojas, copias, modo == "Blanco y negro"))
                importe = f"Importe para el carrito: ${centavos / 100:,.2f}\n"
            except Exception as error:
                QMessageBox.warning(self, "Impresión para venta", str(error))
                return

        respuesta = QMessageBox.question(
            self,
            "Confirmar impresión",
            f"Impresora: {nombre}\n"
            f"Copias: {copias}\n"
            f"Total de hojas: {total}\n{importe}\n"
            "¿Deseas enviar el documento?"
        )

        if respuesta != QMessageBox.StandardButton.Yes:

            return

        self.btn_imprimir.setEnabled(False)

        try:

            if self.impresora is None:

                self.impresora = (
                    self.gestor.crear_impresora(
                        nombre,
                        self.distribucion.configuracion
                    )
                )

            if self.combo_color.currentText() == "Color":

                self.impresora.setColorMode(
                    QPrinter.ColorMode.Color
                )

            else:

                self.impresora.setColorMode(
                    QPrinter.ColorMode.GrayScale
                )

            total_enviado = self.gestor.imprimir(
                impresora=self.impresora,
                gestor_imagenes=self.gestor_imagenes,
                distribucion=self.distribucion,
                hojas=hojas,
                copias=copias
            )

            if destino is not None and total_enviado > 0:
                try:
                    enviar_impresion(destino, centavos, total_enviado, modo)
                except OSError:
                    QMessageBox.warning(self, "Impresión enviada",
                                        f"Captura manualmente ${centavos / 100:,.2f} en Venta rápida.")

            QMessageBox.information(
                self,
                "Documento enviado",
                f"Se enviaron {total_enviado} "
                "páginas al sistema de impresión.\n\n"
                f"Impresora: {nombre}"
            )

            self.accept()

        except Exception as error:

            QMessageBox.critical(
                self,
                "Error de impresión",
                str(error)
            )

        finally:

            self.actualizar_resumen()

    # ==========================================
    # ESTILOS
    # ==========================================

    def aplicar_estilos(self):

        self.setStyleSheet("""
            QDialog, QWidget {
                background-color: #181818;
                color: #EEEEEE;
                font-family: Segoe UI;
                font-size: 13px;
            }

            QLabel#titulo {
                color: #FF9800;
                font-size: 24px;
                font-weight: bold;
            }

            QLabel#subtitulo {
                color: #FF9800;
                font-size: 17px;
                font-weight: bold;
            }

            QLabel#total {
                color: #FF9800;
                font-size: 23px;
                font-weight: bold;
                padding: 8px;
            }

            QFrame#panel {
                background-color: #242424;
                border: 1px solid #444444;
                border-radius: 8px;
                padding: 10px;
            }

            QComboBox, QSpinBox {
                background-color: #303030;
                border: 1px solid #555555;
                border-radius: 6px;
                padding: 10px;
                min-height: 25px;
            }

            QComboBox QAbstractItemView {
                background-color: #303030;
                selection-background-color: #80501A;
            }

            QPushButton {
                background-color: #383838;
                border: none;
                border-radius: 6px;
                padding: 12px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #505050;
            }

            QPushButton#principal {
                background-color: #FF9800;
                color: #181818;
            }

            QPushButton#principal:hover {
                background-color: #FFB74D;
            }

            QPushButton:disabled {
                background-color: #252525;
                color: #666666;
            }
        """)