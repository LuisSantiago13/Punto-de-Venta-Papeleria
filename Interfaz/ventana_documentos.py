import fitz

from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QListWidget,
    QListWidgetItem,
    QFileDialog,
    QMessageBox,
    QComboBox,
    QSpinBox,
    QSplitter,
    QFrame,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
    QApplication
)

from PySide6.QtCore import Qt

from PySide6.QtGui import QImage, QPixmap

from Procesamiento.gestor_documentos import (
    GestorDocumentos
)

from Cotizacion.cotizador_documentos import (
    CotizadorDocumentos
)


class VentanaDocumentos(QDialog):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.gestor = GestorDocumentos()

        self.documento_actual = None
        self.pagina_actual = 0
        self.resultado = None
        self.pixmap_original = None

        self.setWindowTitle(
            "TIGRE PRINT - Documentos"
        )

        self.resize(1450, 850)

        self.setAcceptDrops(True)

        self.crear_interfaz()
        self.aplicar_estilos()

    # ==========================================
    # CREAR INTERFAZ
    # ==========================================

    def crear_interfaz(self):

        layout = QVBoxLayout(self)

        layout.setContentsMargins(
            20, 20, 20, 20
        )

        titulo = QLabel(
            "TIGRE PRINT - DOCUMENTOS"
        )

        titulo.setObjectName("titulo")

        layout.addWidget(titulo)

        layout.addWidget(
            QLabel(
                "PDF | Word | Excel | PowerPoint"
            )
        )

        # BOTONES SUPERIORES

        botones = QHBoxLayout()

        self.btn_cargar = QPushButton(
            "Cargar documentos"
        )

        self.btn_cargar.setObjectName(
            "principal"
        )

        self.btn_cargar.clicked.connect(
            self.cargar_documentos
        )

        self.btn_eliminar = QPushButton(
            "Eliminar documento"
        )

        self.btn_eliminar.clicked.connect(
            self.eliminar_documento
        )

        self.btn_limpiar = QPushButton(
            "Limpiar documentos"
        )

        self.btn_limpiar.clicked.connect(
            self.limpiar_documentos
        )

        botones.addWidget(self.btn_cargar)
        botones.addWidget(self.btn_eliminar)
        botones.addWidget(self.btn_limpiar)
        botones.addStretch()

        layout.addLayout(botones)

        divisor = QSplitter(
            Qt.Orientation.Horizontal
        )

        # ======================================
        # PANEL IZQUIERDO
        # ======================================

        panel_izquierdo = QFrame()

        panel_izquierdo.setObjectName("panel")

        izquierda = QVBoxLayout(
            panel_izquierdo
        )

        izquierda.addWidget(
            QLabel("DOCUMENTOS CARGADOS")
        )

        self.lista_documentos = QListWidget()

        self.lista_documentos.currentItemChanged.connect(
            self.seleccionar_documento
        )

        izquierda.addWidget(
            self.lista_documentos
        )

        self.lbl_documentos = QLabel(
            "Documentos: 0"
        )

        self.lbl_paginas = QLabel(
            "Total de paginas: 0"
        )

        izquierda.addWidget(
            self.lbl_documentos
        )

        izquierda.addWidget(
            self.lbl_paginas
        )

        divisor.addWidget(
            panel_izquierdo
        )

        # ======================================
        # PANEL CENTRAL - VISTA PREVIA
        # ======================================

        panel_central = QFrame()

        panel_central.setObjectName("panel")

        centro = QVBoxLayout(panel_central)

        centro.addWidget(
            QLabel("VISTA PREVIA")
        )

        self.vista_previa = QLabel(
            "Selecciona un documento"
        )

        self.vista_previa.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.vista_previa.setMinimumSize(
            300, 350
        )

        self.vista_previa.setObjectName(
            "vista"
        )

        centro.addWidget(
            self.vista_previa, 1
        )

        navegacion = QHBoxLayout()

        self.btn_anterior = QPushButton(
            "Anterior"
        )

        self.btn_anterior.clicked.connect(
            self.pagina_anterior
        )

        self.lbl_pagina = QLabel(
            "Pagina 0 de 0"
        )

        self.lbl_pagina.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.btn_siguiente = QPushButton(
            "Siguiente"
        )

        self.btn_siguiente.clicked.connect(
            self.pagina_siguiente
        )

        navegacion.addWidget(
            self.btn_anterior
        )

        navegacion.addWidget(
            self.lbl_pagina, 1
        )

        navegacion.addWidget(
            self.btn_siguiente
        )

        centro.addLayout(navegacion)

        self.lbl_medidas = QLabel()

        centro.addWidget(
            self.lbl_medidas
        )

        divisor.addWidget(
            panel_central
        )

        # ======================================
        # PANEL DERECHO - COTIZACION
        # ======================================

        panel_derecho = QFrame()

        panel_derecho.setObjectName("panel")

        derecha = QVBoxLayout(panel_derecho)

        derecha.addWidget(
            QLabel("CONFIGURACION DE IMPRESION")
        )

        derecha.addWidget(
            QLabel("Modo de impresion:")
        )

        self.combo_modo = QComboBox()

        self.combo_modo.addItems([
            "Automatico",
            "Blanco y negro",
            "Color"
        ])

        self.combo_modo.currentTextChanged.connect(
            self.cambiar_modo
        )

        derecha.addWidget(
            self.combo_modo
        )

        derecha.addWidget(
            QLabel("Cantidad de copias:")
        )

        self.spin_copias = QSpinBox()

        self.spin_copias.setRange(1, 999)

        self.spin_copias.valueChanged.connect(
            self.invalidar_cotizacion
        )

        derecha.addWidget(
            self.spin_copias
        )

        self.btn_cotizar = QPushButton(
            "Analizar y calcular precio"
        )

        self.btn_cotizar.setObjectName(
            "principal"
        )

        self.btn_cotizar.clicked.connect(
            self.calcular_cotizacion
        )

        derecha.addWidget(
            self.btn_cotizar
        )

        self.lbl_bn = QLabel(
            "Blanco y negro: 0"
        )

        self.lbl_color = QLabel(
            "Color: 0"
        )

        self.lbl_tarifa = QLabel(
            "Tarifa B/N: --"
        )

        self.lbl_subtotal_bn = QLabel(
            "Subtotal B/N: $0.00"
        )

        self.lbl_subtotal_color = QLabel(
            "Subtotal color: $0.00"
        )

        self.lbl_costo = QLabel(
            "Costo estimado: $0.00"
        )

        self.lbl_ganancia = QLabel(
            "Ganancia estimada: $0.00"
        )

        self.lbl_ganancia.setObjectName(
            "ganancia"
        )

        self.lbl_total = QLabel(
            "TOTAL: $0.00"
        )

        self.lbl_total.setObjectName(
            "total"
        )

        self.lbl_advertencia = QLabel()

        self.lbl_advertencia.setWordWrap(
            True
        )

        self.lbl_advertencia.setObjectName(
            "advertencia"
        )

        for etiqueta in [
            self.lbl_bn,
            self.lbl_color,
            self.lbl_tarifa,
            self.lbl_subtotal_bn,
            self.lbl_subtotal_color,
            self.lbl_costo,
            self.lbl_ganancia,
            self.lbl_total,
            self.lbl_advertencia
        ]:

            derecha.addWidget(etiqueta)

        self.btn_detalle = QPushButton(
            "Ver detalle por pagina"
        )

        self.btn_detalle.setEnabled(False)

        self.btn_detalle.clicked.connect(
            self.mostrar_detalle
        )

        derecha.addWidget(
            self.btn_detalle
        )

        derecha.addStretch()

        divisor.addWidget(
            panel_derecho
        )

        divisor.setSizes([
            320, 650, 400
        ])

        layout.addWidget(divisor, 1)

        self.btn_cerrar = QPushButton(
            "Cerrar"
        )

        self.btn_cerrar.clicked.connect(
            self.reject
        )

        layout.addWidget(
            self.btn_cerrar
        )

        self.btn_anterior.setEnabled(False)
        self.btn_siguiente.setEnabled(False)

    # ==========================================
    # CARGAR DOCUMENTOS
    # ==========================================

    def cargar_documentos(self):

        rutas, _ = QFileDialog.getOpenFileNames(
            self,
            "Seleccionar documentos",
            "",
            "Documentos compatibles "
            "(*.pdf *.doc *.docx *.docm *.rtf "
            "*.xls *.xlsx *.xlsm *.xlsb "
            "*.ppt *.pptx *.pptm);;"
            "PDF (*.pdf);;"
            "Word (*.doc *.docx);;"
            "Excel (*.xls *.xlsx);;"
            "PowerPoint (*.ppt *.pptx)"
        )

        if rutas:
            self.procesar_documentos(rutas)

    def procesar_documentos(self, rutas):

        QApplication.setOverrideCursor(
            Qt.CursorShape.WaitCursor
        )

        self.btn_cargar.setEnabled(False)

        try:

            agregados, errores = (
                self.gestor.agregar_documentos(
                    rutas
                )
            )

            self.actualizar_lista()

            if errores:

                mensaje = "\n\n".join(
                    f"{error['archivo']}\n"
                    f"{error['error']}"
                    for error in errores
                )

                QMessageBox.warning(
                    self,
                    "Documentos no procesados",
                    mensaje
                )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Error",
                str(error)
            )

        finally:

            QApplication.restoreOverrideCursor()

            self.btn_cargar.setEnabled(True)

    # ==========================================
    # ACTUALIZAR LISTA
    # ==========================================

    def actualizar_lista(self):

        self.lista_documentos.blockSignals(
            True
        )

        self.lista_documentos.clear()

        for documento in (
            self.gestor.obtener_documentos()
        ):

            item = QListWidgetItem(
                f"{documento['nombre']}\n"
                f"{documento['cantidad_paginas']} "
                "paginas"
            )

            item.setData(
                Qt.ItemDataRole.UserRole,
                documento["id"]
            )

            self.lista_documentos.addItem(
                item
            )

        self.lista_documentos.blockSignals(
            False
        )

        self.lbl_documentos.setText(
            f"Documentos: "
            f"{self.gestor.total_documentos()}"
        )

        self.lbl_paginas.setText(
            f"Total de paginas: "
            f"{self.gestor.total_paginas()}"
        )

        self.invalidar_cotizacion()

        if self.lista_documentos.count() > 0:

            self.lista_documentos.setCurrentRow(
                0
            )

        else:

            self.limpiar_vista()

    # ==========================================
    # SELECCIONAR DOCUMENTO
    # ==========================================

    def seleccionar_documento(
        self,
        actual,
        anterior=None
    ):

        if actual is None:

            self.limpiar_vista()
            return

        identificador = actual.data(
            Qt.ItemDataRole.UserRole
        )

        self.documento_actual = (
            self.gestor.obtener_documento(
                identificador
            )
        )

        self.pagina_actual = 0

        self.mostrar_pagina()

    # ==========================================
    # MOSTRAR PAGINA
    # ==========================================

    def mostrar_pagina(self):

        if self.documento_actual is None:
            return

        try:

            with fitz.open(
                self.documento_actual["ruta_pdf"]
            ) as pdf:

                pagina = pdf[
                    self.pagina_actual
                ]

                blanco_negro = (
                    self.combo_modo.currentText()
                    == "Blanco y negro"
                )

                espacio_color = (
                    fitz.csGRAY
                    if blanco_negro
                    else fitz.csRGB
                )

                pixmap = pagina.get_pixmap(
                    dpi=120,
                    colorspace=espacio_color,
                    alpha=False
                )

                formato = (
                    QImage.Format.Format_Grayscale8
                    if blanco_negro
                    else QImage.Format.Format_RGB888
                )

                imagen = QImage(
                    pixmap.samples,
                    pixmap.width,
                    pixmap.height,
                    pixmap.stride,
                    formato
                ).copy()

                self.pixmap_original = (
                    QPixmap.fromImage(imagen)
                )

                self.ajustar_vista()

                self.lbl_pagina.setText(
                    f"Pagina {self.pagina_actual + 1} "
                    f"de {pdf.page_count}"
                )

                ancho = (
                    pagina.rect.width * 2.54 / 72
                )

                alto = (
                    pagina.rect.height * 2.54 / 72
                )

                self.lbl_medidas.setText(
                    f"Medidas: {ancho:.2f} x "
                    f"{alto:.2f} cm"
                )

                self.btn_anterior.setEnabled(
                    self.pagina_actual > 0
                )

                self.btn_siguiente.setEnabled(
                    self.pagina_actual
                    < pdf.page_count - 1
                )

        except Exception as error:

            self.pixmap_original = None

            self.vista_previa.clear()

            self.vista_previa.setText(
                "No fue posible mostrar la pagina."
            )

            QMessageBox.critical(
                self,
                "Error de visualizacion",
                str(error)
            )

    def ajustar_vista(self):

        if self.pixmap_original is None:
            return

        pixmap = self.pixmap_original.scaled(
            self.vista_previa.contentsRect().size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )

        self.vista_previa.setPixmap(
            pixmap
        )

    def resizeEvent(self, evento):

        super().resizeEvent(evento)

        if hasattr(self, "vista_previa"):
            self.ajustar_vista()

    # ==========================================
    # NAVEGACION
    # ==========================================

    def pagina_anterior(self):

        if self.pagina_actual > 0:

            self.pagina_actual -= 1

            self.mostrar_pagina()

    def pagina_siguiente(self):

        if self.documento_actual is None:
            return

        total = self.documento_actual[
            "cantidad_paginas"
        ]

        if self.pagina_actual < total - 1:

            self.pagina_actual += 1

            self.mostrar_pagina()

    def cambiar_modo(self, *args):

        self.invalidar_cotizacion()

        self.mostrar_pagina()

    # ==========================================
    # CALCULAR COTIZACION
    # ==========================================

    def calcular_cotizacion(self):

        documentos = (
            self.gestor.obtener_documentos()
        )

        if not documentos:

            QMessageBox.warning(
                self,
                "Sin documentos",
                "Primero carga un documento."
            )

            return

        self.invalidar_cotizacion()

        self.btn_cotizar.setEnabled(False)

        self.btn_cotizar.setText(
            "Analizando documentos..."
        )

        QApplication.setOverrideCursor(
            Qt.CursorShape.WaitCursor
        )

        try:

            cotizador = CotizadorDocumentos()

            self.resultado = cotizador.cotizar(
                documentos=documentos,
                modo=self.combo_modo.currentText(),
                copias=self.spin_copias.value()
            )

            self.mostrar_resultado()

        except Exception as error:

            QMessageBox.critical(
                self,
                "Error de cotizacion",
                str(error)
            )

        finally:

            QApplication.restoreOverrideCursor()

            self.btn_cotizar.setEnabled(True)

            self.btn_cotizar.setText(
                "Analizar y calcular precio"
            )

    def mostrar_resultado(self):

        r = self.resultado

        self.lbl_bn.setText(
            f"Blanco y negro: {r['cantidad_bn']}"
        )

        self.lbl_color.setText(
            f"Color: {r['cantidad_color']}"
        )

        self.lbl_tarifa.setText(
            f"Tarifa B/N: ${r['tarifa_bn']:.2f}"
        )

        self.lbl_subtotal_bn.setText(
            f"Subtotal B/N: "
            f"${r['subtotal_bn']:.2f}"
        )

        self.lbl_subtotal_color.setText(
            f"Subtotal color: "
            f"${r['subtotal_color']:.2f}"
        )

        self.lbl_costo.setText(
            f"Costo estimado: "
            f"${r['costo_total']:.2f}"
        )

        self.lbl_ganancia.setText(
            f"Ganancia estimada: "
            f"${r['ganancia_total']:.2f}"
        )

        self.lbl_total.setText(
            f"TOTAL: ${r['precio_total']:.2f}"
        )

        if r["paginas_perdida"] > 0:

            self.lbl_advertencia.setText(
                "Advertencia: "
                f"{r['paginas_perdida']} impresiones "
                "tienen un precio inferior al "
                "costo estimado."
            )

        else:

            self.lbl_advertencia.clear()

        self.btn_detalle.setEnabled(True)

    # ==========================================
    # INVALIDAR COTIZACION
    # ==========================================

    def invalidar_cotizacion(self, *args):

        self.resultado = None

        self.lbl_bn.setText(
            "Blanco y negro: --"
        )

        self.lbl_color.setText(
            "Color: --"
        )

        self.lbl_tarifa.setText(
            "Tarifa B/N: --"
        )

        self.lbl_subtotal_bn.setText(
            "Subtotal B/N: --"
        )

        self.lbl_subtotal_color.setText(
            "Subtotal color: --"
        )

        self.lbl_costo.setText(
            "Costo estimado: --"
        )

        self.lbl_ganancia.setText(
            "Ganancia estimada: --"
        )

        self.lbl_total.setText(
            "PENDIENTE DE COTIZAR"
        )

        self.lbl_advertencia.clear()

        self.btn_detalle.setEnabled(False)

    # ==========================================
    # DETALLE POR PAGINA
    # ==========================================

    def mostrar_detalle(self):

        if self.resultado is None:
            return

        ventana = QDialog(self)

        ventana.setWindowTitle(
            "Detalle de consumo y precios"
        )

        ventana.resize(1200, 650)

        layout = QVBoxLayout(ventana)

        tabla = QTableWidget()

        columnas = [
            "Documento",
            "Pagina",
            "Tipo",
            "Cian",
            "Magenta",
            "Amarillo",
            "Negro",
            "Costo",
            "Precio"
        ]

        tabla.setColumnCount(
            len(columnas)
        )

        tabla.setHorizontalHeaderLabels(
            columnas
        )

        paginas = self.resultado["paginas"]

        tabla.setRowCount(
            len(paginas)
        )

        tabla.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        tabla.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        for fila, pagina in enumerate(paginas):

            cobertura = pagina["cobertura"]

            valores = [
                pagina["documento"],
                str(pagina["numero"]),
                pagina["modo_impresion"],
                f"{cobertura['cian']:.2f}%",
                f"{cobertura['magenta']:.2f}%",
                f"{cobertura['amarillo']:.2f}%",
                f"{cobertura['negro']:.2f}%",
                f"${pagina['costo_produccion']:.2f}",
                f"${pagina['precio_venta']:.2f}"
            ]

            for columna, valor in enumerate(
                valores
            ):

                item = QTableWidgetItem(
                    valor
                )

                item.setTextAlignment(
                    Qt.AlignmentFlag.AlignCenter
                )

                tabla.setItem(
                    fila,
                    columna,
                    item
                )

        layout.addWidget(tabla)

        layout.addWidget(
            QLabel(
                "Los precios mostrados corresponden "
                "a una impresion de cada pagina."
            )
        )

        boton = QPushButton("Cerrar")

        boton.clicked.connect(
            ventana.accept
        )

        layout.addWidget(boton)

        ventana.exec()

    # ==========================================
    # ELIMINAR DOCUMENTOS
    # ==========================================

    def eliminar_documento(self):

        item = (
            self.lista_documentos.currentItem()
        )

        if item is None:
            return

        identificador = item.data(
            Qt.ItemDataRole.UserRole
        )

        self.gestor.eliminar_documento(
            identificador
        )

        self.actualizar_lista()

    def limpiar_documentos(self):

        respuesta = QMessageBox.question(
            self,
            "Limpiar documentos",
            "Deseas eliminar todos los "
            "documentos cargados?"
        )

        if respuesta != (
            QMessageBox.StandardButton.Yes
        ):

            return

        self.gestor.limpiar()

        self.actualizar_lista()

    def limpiar_vista(self):

        self.documento_actual = None

        self.pagina_actual = 0

        self.pixmap_original = None

        self.vista_previa.clear()

        self.vista_previa.setText(
            "Selecciona un documento"
        )

        self.lbl_pagina.setText(
            "Pagina 0 de 0"
        )

        self.lbl_medidas.clear()

        self.btn_anterior.setEnabled(False)

        self.btn_siguiente.setEnabled(False)

    # ==========================================
    # ARRASTRAR DOCUMENTOS
    # ==========================================

    def dragEnterEvent(self, evento):

        if evento.mimeData().hasUrls():

            evento.acceptProposedAction()

    def dropEvent(self, evento):

        rutas = [
            url.toLocalFile()
            for url in evento.mimeData().urls()
            if url.isLocalFile()
        ]

        if rutas:

            self.procesar_documentos(rutas)

            evento.acceptProposedAction()

    # ==========================================
    # CERRAR VENTANA
    # ==========================================

    def done(self, resultado):

        self.gestor.cerrar()

        super().done(resultado)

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
                font-size: 28px;
                font-weight: bold;
            }

            QLabel#total {
                color: #FF9800;
                font-size: 25px;
                font-weight: bold;
                padding: 10px;
            }

            QLabel#ganancia {
                color: #81C784;
                font-weight: bold;
            }

            QLabel#advertencia {
                color: #FF7777;
                font-weight: bold;
            }

            QLabel#vista {
                background-color: #353535;
                border-radius: 6px;
            }

            QFrame#panel {
                background-color: #242424;
                border: 1px solid #444444;
                border-radius: 8px;
            }

            QListWidget, QTableWidget {
                background-color: #242424;
                border: 1px solid #444444;
                border-radius: 6px;
            }

            QListWidget::item {
                padding: 12px;
                border-bottom: 1px solid #444444;
            }

            QListWidget::item:selected {
                background-color: #80501A;
                color: white;
            }

            QHeaderView::section {
                background-color: #383838;
                color: #FF9800;
                padding: 8px;
                border: none;
            }

            QComboBox, QSpinBox {
                background-color: #303030;
                border: 1px solid #555555;
                border-radius: 6px;
                padding: 10px;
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