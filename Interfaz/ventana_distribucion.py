from dataclasses import replace

from Interfaz.ventana_impresion import (
    VentanaImpresion
)

from PIL import Image, ImageOps

from PySide6.QtWidgets import (
    QDoubleSpinBox,
    QInputDialog
)

from Interfaz.editor_imagen import ImagenEditable

from PySide6.QtWidgets import (
    QDialog,
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QListWidget,
    QListWidgetItem,
    QAbstractItemView,
    QComboBox,
    QSpinBox,
    QSplitter,
    QFrame,
    QFileDialog,
    QMessageBox,
    QGraphicsView,
    QGraphicsScene,
    QGraphicsPixmapItem,
    QCheckBox
)

from PySide6.QtCore import Qt, QSize, QRectF

from PySide6.QtGui import (
    QImage,
    QPixmap,
    QIcon,
    QColor,
    QPen,
    QBrush,
    QPainter
)

from Procesamiento.distribucion import (
    GestorDistribucion,
    TAMANOS_PAPEL
)

from Procesamiento.generador_pdf import (
    GeneradorPDF
)


class VentanaDistribucion(QDialog):

    def __init__(self, gestor_imagenes, parent=None):

        super().__init__(parent)

        self.gestor_imagenes = gestor_imagenes

        self.distribucion = GestorDistribucion()

        self.hoja_actual = 0

        self.setWindowTitle(
            "TIGRE PRINT - Distribución de imágenes"
        )

        self.resize(1450, 850)

        self.crear_interfaz()
        self.aplicar_estilos()

        self.cargar_imagenes()
        self.actualizar_hojas()


    def abrir_impresion(self):

        if not self.distribucion.hojas_con_imagenes():

            QMessageBox.warning(
                self,
                "Documento vacío",
                "Primero debes asignar imágenes "
                "a las hojas."
            )

            return

        ventana = VentanaImpresion(
            gestor_imagenes=self.gestor_imagenes,
            distribucion=self.distribucion,
            hoja_actual=self.hoja_actual,
            parent=self
        )

        ventana.exec()


    # ==========================================
    # CONVERSIÓN DE IMÁGENES
    # ==========================================

    def convertir_pixmap(self, imagen):

        imagen = imagen.convert("RGBA")

        datos = imagen.tobytes("raw", "RGBA")

        qimage = QImage(
            datos,
            imagen.width,
            imagen.height,
            imagen.width * 4,
            QImage.Format.Format_RGBA8888
        ).copy()

        return QPixmap.fromImage(qimage)

    # ==========================================
    # INTERFAZ
    # ==========================================

    def crear_interfaz(self):

        layout = QVBoxLayout(self)

        layout.setContentsMargins(
            20, 20, 20, 20
        )

        titulo = QLabel(
            "DISTRIBUCIÓN DE IMÁGENES"
        )

        titulo.setObjectName("titulo")

        layout.addWidget(titulo)

        subtitulo = QLabel(
            "Configura las hojas del documento "
            "antes de imprimir"
        )

        layout.addWidget(subtitulo)

        # ======================================
        # CONFIGURACIÓN DE PAPEL
        # ======================================

        configuracion = QHBoxLayout()

        self.combo_papel = QComboBox()

        self.combo_papel.addItems(
            list(TAMANOS_PAPEL.keys())
        )

        self.combo_orientacion = QComboBox()

        self.combo_orientacion.addItems([
            "Vertical",
            "Horizontal"
        ])

        self.spin_margen = QSpinBox()

        self.spin_margen.setRange(0, 30)
        self.spin_margen.setValue(7)
        self.spin_margen.setSuffix(" mm")

        self.spin_separacion = QSpinBox()

        self.spin_separacion.setRange(0, 20)
        self.spin_separacion.setValue(3)
        self.spin_separacion.setSuffix(" mm")

        self.combo_distribucion = QComboBox()

        self.combo_distribucion.addItems([
            "Aprovechar huecos",
            "Cuadrícula uniforme",
            "Medida exacta"
        ])

        self.spin_medida_ancho = QDoubleSpinBox()
        self.spin_medida_ancho.setRange(1, 100)
        self.spin_medida_ancho.setDecimals(1)
        self.spin_medida_ancho.setValue(10)
        self.spin_medida_ancho.setSuffix(" cm")

        self.spin_medida_alto = QDoubleSpinBox()
        self.spin_medida_alto.setRange(1, 100)
        self.spin_medida_alto.setDecimals(1)
        self.spin_medida_alto.setValue(15)
        self.spin_medida_alto.setSuffix(" cm")

        configuracion.addWidget(
            QLabel("Papel:")
        )

        configuracion.addWidget(
            self.combo_papel
        )

        configuracion.addWidget(
            QLabel("Orientación:")
        )

        configuracion.addWidget(
            self.combo_orientacion
        )

        configuracion.addWidget(
            QLabel("Margen:")
        )

        configuracion.addWidget(
            self.spin_margen
        )

        configuracion.addWidget(
            QLabel("Separación:")
        )

        configuracion.addWidget(
            self.spin_separacion
        )

        configuracion.addWidget(
            QLabel("Acomodo:")
        )

        configuracion.addWidget(
            self.combo_distribucion
        )

        configuracion.addWidget(
            QLabel("Medida máxima:")
        )

        configuracion.addWidget(
            self.spin_medida_ancho
        )

        configuracion.addWidget(
            QLabel("×")
        )

        configuracion.addWidget(
            self.spin_medida_alto
        )

        configuracion.addStretch()

        layout.addLayout(configuracion)

        # ======================================
        # DIVISOR PRINCIPAL
        # ======================================

        divisor = QSplitter(
            Qt.Orientation.Horizontal
        )

        # ======================================
        # PANEL IZQUIERDO: IMÁGENES
        # ======================================

        panel_imagenes = QFrame()

        panel_imagenes.setObjectName("panel")

        layout_imagenes = QVBoxLayout(
            panel_imagenes
        )

        layout_imagenes.addWidget(
            self.crear_titulo("IMÁGENES CARGADAS")
        )

        self.lista_imagenes = QListWidget()

        self.lista_imagenes.setViewMode(
            QListWidget.ViewMode.IconMode
        )

        self.lista_imagenes.setResizeMode(
            QListWidget.ResizeMode.Adjust
        )

        self.lista_imagenes.setMovement(
            QListWidget.Movement.Static
        )

        self.lista_imagenes.setIconSize(
            QSize(130, 100)
        )

        self.lista_imagenes.setGridSize(
            QSize(155, 135)
        )

        self.lista_imagenes.setSelectionMode(
            QAbstractItemView.SelectionMode
            .ExtendedSelection
        )

        layout_imagenes.addWidget(
            self.lista_imagenes
        )

        self.btn_asignar = QPushButton(
            "Asignar imágenes a la hoja"
        )

        self.btn_asignar.setObjectName(
            "principal"
        )

        self.btn_asignar.clicked.connect(
            self.asignar_imagenes
        )

        layout_imagenes.addWidget(
            self.btn_asignar
        )

        self.btn_todas = QPushButton(
            "Asignar todas a esta hoja"
        )

        self.btn_todas.clicked.connect(
            self.asignar_todas
        )

        layout_imagenes.addWidget(
            self.btn_todas
        )

        # ======================================
        # PANEL CENTRAL: HOJAS
        # ======================================

        panel_hojas = QFrame()

        panel_hojas.setObjectName("panel")

        layout_hojas = QVBoxLayout(
            panel_hojas
        )

        layout_hojas.addWidget(
            self.crear_titulo("ADMINISTRAR HOJAS")
        )

        self.btn_nueva = QPushButton(
            "+ Nueva hoja"
        )

        self.btn_nueva.clicked.connect(
            self.nueva_hoja
        )

        layout_hojas.addWidget(
            self.btn_nueva
        )

        self.lista_hojas = QListWidget()

        self.lista_hojas.currentRowChanged.connect(
            self.cambiar_hoja
        )

        layout_hojas.addWidget(
            self.lista_hojas
        )

        layout_hojas.addWidget(
            QLabel("Imágenes de la hoja:")
        )

        self.lista_asignadas = QListWidget()

        self.lista_asignadas.setSelectionMode(
            QAbstractItemView.SelectionMode
            .ExtendedSelection
        )

        layout_hojas.addWidget(
            self.lista_asignadas
        )

        self.btn_quitar = QPushButton(
            "Quitar imágenes seleccionadas"
        )

        self.btn_quitar.clicked.connect(
            self.quitar_imagenes
        )

        layout_hojas.addWidget(
            self.btn_quitar
        )

        self.btn_vaciar = QPushButton(
            "Vaciar hoja"
        )

        self.btn_vaciar.clicked.connect(
            self.vaciar_hoja
        )

        layout_hojas.addWidget(
            self.btn_vaciar
        )

        self.btn_eliminar = QPushButton(
            "Eliminar hoja"
        )

        self.btn_eliminar.setObjectName(
            "peligro"
        )

        self.btn_eliminar.clicked.connect(
            self.eliminar_hoja
        )

        layout_hojas.addWidget(
            self.btn_eliminar
        )

        # ======================================
        # PANEL DERECHO: VISTA PREVIA
        # ======================================

        panel_vista = QFrame()

        panel_vista.setObjectName("panel")

        layout_vista = QVBoxLayout(
            panel_vista
        )

        layout_vista.addWidget(
            self.crear_titulo("VISTA PREVIA")
        )

        herramientas = QHBoxLayout()

        self.btn_automatico = QPushButton(
            "Automático"
        )

        self.btn_rotar = QPushButton(
            "Rotar 90°"
        )

        self.btn_centrar = QPushButton(
            "Centrar"
        )

        self.btn_duplicar = QPushButton(
            "Duplicar"
        )

        self.btn_medidas = QPushButton(
            "Medidas"
        )

        self.btn_medida_todas = QPushButton(
            "Medida común"
        )

        self.btn_automatico.clicked.connect(
            self.restaurar_automatico
        )

        self.btn_rotar.clicked.connect(
            self.rotar_imagen
        )

        self.btn_centrar.clicked.connect(
            self.centrar_imagen
        )

        self.btn_duplicar.clicked.connect(
            self.duplicar_imagen
        )

        self.btn_medidas.clicked.connect(
            self.modificar_medidas
        )

        self.btn_medida_todas.clicked.connect(
            self.modificar_medidas_todas
        )

        herramientas.addWidget(
            self.btn_automatico
        )

        herramientas.addWidget(
            self.btn_rotar
        )

        herramientas.addWidget(
            self.btn_centrar
        )

        herramientas.addWidget(
            self.btn_duplicar
        )

        herramientas.addWidget(
            self.btn_medidas
        )

        herramientas.addWidget(
            self.btn_medida_todas
        )

        layout_vista.addLayout(herramientas)

        self.lbl_propiedades = QLabel(
            "Selecciona una imagen para editarla"
        )

        self.lbl_propiedades.setWordWrap(True)

        layout_vista.addWidget(
            self.lbl_propiedades
        )


        self.escena = QGraphicsScene(self)

        self.escena.selectionChanged.connect(
            self.actualizar_propiedades
        )

        self.vista = QGraphicsView(
            self.escena
        )

        self.vista.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )

        self.vista.setRenderHint(
            QPainter.RenderHint
            .SmoothPixmapTransform
        )

        self.vista.setBackgroundBrush(
            QBrush(QColor("#353535"))
        )

        self.vista.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        self.vista.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        layout_vista.addWidget(
            self.vista,
            1
        )

        navegacion = QHBoxLayout()

        self.btn_anterior = QPushButton(
            "Anterior"
        )

        self.btn_siguiente = QPushButton(
            "Siguiente"
        )

        self.lbl_pagina = QLabel(
            "Hoja 1 de 1"
        )

        self.lbl_pagina.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.btn_anterior.clicked.connect(
            self.hoja_anterior
        )

        self.btn_siguiente.clicked.connect(
            self.hoja_siguiente
        )

        navegacion.addWidget(
            self.btn_anterior
        )

        navegacion.addWidget(
            self.lbl_pagina,
            1
        )

        navegacion.addWidget(
            self.btn_siguiente
        )

        layout_vista.addLayout(
            navegacion
        )

        self.lbl_medidas = QLabel()

        self.lbl_medidas.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout_vista.addWidget(
            self.lbl_medidas
        )

        # AGREGAR PANELES

        divisor.addWidget(panel_imagenes)
        divisor.addWidget(panel_hojas)
        divisor.addWidget(panel_vista)

        divisor.setSizes([
            420, 320, 650
        ])

        layout.addWidget(divisor, 1)

        # ======================================
        # PARTE INFERIOR
        # ======================================

        inferior = QHBoxLayout()

        self.lbl_resumen = QLabel()

        inferior.addWidget(
            self.lbl_resumen,
            1
        )



        self.btn_pdf = QPushButton(
            "Generar PDF"
        )

        self.btn_pdf.setObjectName(
            "principal"
        )

        self.btn_pdf.clicked.connect(
            self.generar_pdf
        )

        inferior.addWidget(
            self.btn_pdf
        )


        self.btn_imprimir = QPushButton(
            "Imprimir"
        )

        self.btn_imprimir.setObjectName(
            "principal"
        )

        self.btn_imprimir.clicked.connect(
            self.abrir_impresion
        )

        inferior.addWidget(
            self.btn_imprimir
        )


        self.btn_cerrar = QPushButton(
            "Cerrar"
        )

        self.btn_cerrar.clicked.connect(
            self.close
        )

        inferior.addWidget(
            self.btn_cerrar
        )

        layout.addLayout(inferior)

        # EVENTOS DE CONFIGURACIÓN

        self.combo_papel.currentTextChanged.connect(
            self.actualizar_configuracion
        )

        self.combo_orientacion.currentTextChanged.connect(
            self.actualizar_configuracion
        )

        self.spin_margen.valueChanged.connect(
            self.actualizar_configuracion
        )

        self.spin_separacion.valueChanged.connect(
            self.actualizar_configuracion
        )

        self.combo_distribucion.currentTextChanged.connect(
            self.actualizar_configuracion
        )

        self.spin_medida_ancho.valueChanged.connect(
            self.actualizar_configuracion
        )

        self.spin_medida_alto.valueChanged.connect(
            self.actualizar_configuracion
        )

    def crear_titulo(self, texto):

        etiqueta = QLabel(texto)

        etiqueta.setObjectName(
            "titulo_panel"
        )

        return etiqueta

    # ==========================================
    # CARGAR IMÁGENES
    # ==========================================

    def cargar_imagenes(self):

        self.lista_imagenes.clear()

        for imagen in (
            self.gestor_imagenes.obtener_imagenes()
        ):

            pixmap = self.convertir_pixmap(
                imagen["miniatura"]
            )

            item = QListWidgetItem(
                QIcon(pixmap),
                f"Imagen {imagen['id']}"
            )

            item.setData(
                Qt.ItemDataRole.UserRole,
                imagen["id"]
            )

            item.setToolTip(
                imagen["nombre"]
            )

            self.lista_imagenes.addItem(
                item
            )

    # ==========================================
    # ADMINISTRAR HOJAS
    # ==========================================

    def actualizar_hojas(self):

        self.lista_hojas.blockSignals(True)

        self.lista_hojas.clear()

        for indice, hoja in enumerate(
            self.distribucion.hojas
        ):

            numeros = ", ".join(
                str(n)
                for n in hoja.imagenes
            )

            if not numeros:
                numeros = "Vacía"

            item = QListWidgetItem(
                f"Hoja {indice + 1}\n"
                f"Imágenes: {numeros}"
            )

            item.setSizeHint(
                QSize(100, 60)
            )

            self.lista_hojas.addItem(
                item
            )

        self.hoja_actual = max(
            0,
            min(
                self.hoja_actual,
                self.distribucion.total_hojas() - 1
            )
        )

        self.lista_hojas.setCurrentRow(
            self.hoja_actual
        )

        self.lista_hojas.blockSignals(False)

        self.actualizar_asignadas()
        self.actualizar_vista()

    def actualizar_asignadas(self):

        self.lista_asignadas.clear()

        hoja = self.distribucion.obtener_hoja(
            self.hoja_actual
        )

        if hoja is None:
            return

        for imagen_id in hoja.imagenes:

            item = QListWidgetItem(
                f"Imagen {imagen_id}"
            )

            item.setData(
                Qt.ItemDataRole.UserRole,
                imagen_id
            )

            self.lista_asignadas.addItem(
                item
            )

    def nueva_hoja(self):

        self.distribucion.crear_hoja()

        self.hoja_actual = (
            self.distribucion.total_hojas() - 1
        )

        self.actualizar_hojas()

    def cambiar_hoja(self, indice):

        if indice < 0:
            return

        self.hoja_actual = indice

        self.actualizar_asignadas()
        self.actualizar_vista()

    def eliminar_hoja(self):

        respuesta = QMessageBox.question(
            self,
            "Eliminar hoja",
            "¿Deseas eliminar esta hoja?"
        )

        if respuesta != (
            QMessageBox.StandardButton.Yes
        ):
            return

        self.distribucion.eliminar_hoja(
            self.hoja_actual
        )

        self.actualizar_hojas()

    def vaciar_hoja(self):

        self.distribucion.vaciar_hoja(
            self.hoja_actual
        )

        self.actualizar_hojas()

    # ==========================================
    # ASIGNACIÓN DE IMÁGENES
    # ==========================================

    def asignar_imagenes(self):

        seleccionadas = (
            self.lista_imagenes.selectedItems()
        )

        if not seleccionadas:

            QMessageBox.information(
                self,
                "Seleccionar imágenes",
                "Selecciona las imágenes "
                "que deseas agregar."
            )

            return

        identificadores = [
            item.data(
                Qt.ItemDataRole.UserRole
            )
            for item in seleccionadas
        ]

        self.distribucion.asignar_imagenes(
            self.hoja_actual,
            identificadores
        )

        self.lista_imagenes.clearSelection()

        self.actualizar_hojas()

    def asignar_todas(self):

        identificadores = [
            imagen["id"]
            for imagen in (
                self.gestor_imagenes
                .obtener_imagenes()
            )
        ]

        self.distribucion.asignar_imagenes(
            self.hoja_actual,
            identificadores
        )

        self.actualizar_hojas()

    def quitar_imagenes(self):

        identificadores = [
            item.data(
                Qt.ItemDataRole.UserRole
            )
            for item in (
                self.lista_asignadas.selectedItems()
            )
        ]

        self.distribucion.quitar_imagenes(
            self.hoja_actual,
            identificadores
        )

        self.actualizar_hojas()

    # ==========================================
    # CONFIGURACIÓN
    # ==========================================

    def actualizar_configuracion(self, *args):

        configuracion = (
            self.distribucion.configuracion
        )

        configuracion.papel = (
            self.combo_papel.currentText()
        )

        configuracion.orientacion = (
            self.combo_orientacion.currentText()
        )

        configuracion.margen = (
            self.spin_margen.value()
        )

        configuracion.separacion = (
            self.spin_separacion.value()
        )

        configuracion.modo_distribucion = (
            self.combo_distribucion.currentText()
        )

        configuracion.medida_ancho = (
            self.spin_medida_ancho.value() * 10
        )

        configuracion.medida_alto = (
            self.spin_medida_alto.value() * 10
        )

        # Recalcular todas las hojas cuando
        # cambia la configuración del papel.

        for hoja in self.distribucion.hojas:

            hoja.posiciones_manuales.clear()

        self.actualizar_vista()

    # ==========================================
    # VISTA PREVIA
    # ==========================================

    def actualizar_vista(self):

        self.escena.clear()

        ancho, alto = (
            self.distribucion
            .configuracion.dimensiones()
        )

        self.escena.setSceneRect(
            -5,
            -5,
            ancho + 10,
            alto + 10
        )

        # Dibujar papel

        papel = self.escena.addRect(
            QRectF(0, 0, ancho, alto),
            QPen(QColor("#BBBBBB")),
            QBrush(QColor("#FFFFFF"))
        )

        papel.setZValue(-100)

        margen = (
            self.distribucion.configuracion.margen
        )

        lapiz = QPen(
            QColor("#BBBBBB")
        )

        lapiz.setStyle(
            Qt.PenStyle.DashLine
        )

        lapiz.setWidthF(0.3)

        marco = self.escena.addRect(
            QRectF(
                margen,
                margen,
                ancho - margen * 2,
                alto - margen * 2
            ),
            lapiz
        )

        marco.setZValue(-90)

        hoja = self.distribucion.obtener_hoja(
            self.hoja_actual
        )

        error_distribucion = None

        if hoja is not None:

            try:

                posiciones = (
                    self.distribucion
                    .activar_edicion_manual(
                        hoja,
                        self.gestor_imagenes
                    )
                )

                for indice, posicion in enumerate(
                    posiciones
                ):

                    imagen = (
                        self.gestor_imagenes
                        .obtener_imagen(
                            posicion.imagen_id
                        )
                    )

                    if imagen is None:
                        continue

                    with Image.open(
                        imagen["ruta"]
                    ) as original:

                        foto = ImageOps.exif_transpose(
                            original
                        ).convert("RGBA")

                        if posicion.rotacion:

                            foto = foto.rotate(
                                -posicion.rotacion,
                                expand=True
                            )

                        foto.thumbnail(
                            (1600, 1600)
                        )

                        pixmap = self.convertir_pixmap(
                            foto
                        )

                    elemento = ImagenEditable(
                        pixmap=pixmap,
                        posicion=posicion,
                        distribucion=self.distribucion,
                        callback=self.actualizar_propiedades
                    )

                    elemento.setZValue(indice + 1)

                    self.escena.addItem(
                        elemento
                    )

            except Exception as error:

                error_distribucion = str(error)

        self.ajustar_vista()

        self.lbl_pagina.setText(
            f"Hoja {self.hoja_actual + 1} "
            f"de {self.distribucion.total_hojas()}"
        )

        self.lbl_medidas.setText(
            f"{ancho / 10:.2f} × "
            f"{alto / 10:.2f} cm"
        )

        self.btn_anterior.setEnabled(
            self.hoja_actual > 0
        )

        self.btn_siguiente.setEnabled(
            self.hoja_actual <
            self.distribucion.total_hojas() - 1
        )

        self.actualizar_resumen()
        self.actualizar_propiedades()

        if error_distribucion:

            self.lbl_resumen.setText(
                error_distribucion
            )
    def ajustar_vista(self):

        self.vista.fitInView(
            self.escena.sceneRect(),
            Qt.AspectRatioMode.KeepAspectRatio
        )

    def resizeEvent(self, evento):

        super().resizeEvent(evento)

        if hasattr(self, "vista"):
            self.ajustar_vista()

    def showEvent(self, evento):

        super().showEvent(evento)

        self.ajustar_vista()

    def hoja_anterior(self):

        if self.hoja_actual > 0:

            self.lista_hojas.setCurrentRow(
                self.hoja_actual - 1
            )

    def hoja_siguiente(self):

        if self.hoja_actual < (
            self.distribucion.total_hojas() - 1
        ):

            self.lista_hojas.setCurrentRow(
                self.hoja_actual + 1
            )

    # ==========================================
    # RESUMEN
    # ==========================================

    def actualizar_resumen(self):

        asignadas = len(
            self.distribucion.imagenes_asignadas()
        )

        total = self.gestor_imagenes.cantidad()

        hojas = len(
            self.distribucion.hojas_con_imagenes()
        )

        impresiones = (
            self.distribucion.total_imagenes()
        )

        self.lbl_resumen.setText(
            f"Imágenes asignadas: {asignadas}/{total}"
            f"   |   Hojas a imprimir: {hojas}"
            f"   |   Imágenes a imprimir: {impresiones}"
        )

    # ==========================================
    # GENERAR PDF
    # ==========================================

    def generar_pdf(self):

        if not self.distribucion.hojas_con_imagenes():

            QMessageBox.warning(
                self,
                "Documento vacío",
                "Agrega imágenes a las hojas."
            )

            return

        # Verificar imágenes sin asignar

        todas = {
            imagen["id"]
            for imagen in (
                self.gestor_imagenes
                .obtener_imagenes()
            )
        }

        faltantes = (
            todas
            - self.distribucion.imagenes_asignadas()
        )

        if faltantes:

            numeros = ", ".join(
                str(n)
                for n in sorted(faltantes)
            )

            respuesta = QMessageBox.question(
                self,
                "Imágenes sin asignar",
                f"Las imágenes {numeros} no están "
                "asignadas a ninguna hoja.\n\n"
                "¿Deseas continuar?"
            )

            if respuesta != (
                QMessageBox.StandardButton.Yes
            ):
                return

        destino, _ = QFileDialog.getSaveFileName(
            self,
            "Guardar documento",
            "Pedido_TigrePrint.pdf",
            "Documento PDF (*.pdf)"
        )

        if not destino:
            return

        if not destino.lower().endswith(".pdf"):
            destino += ".pdf"

        try:

            generador = GeneradorPDF(
                self.gestor_imagenes,
                self.distribucion
            )

            archivo = generador.generar(
                destino
            )

            QMessageBox.information(
                self,
                "PDF generado",
                "Documento generado correctamente.\n\n"
                f"{archivo}"
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Error al generar PDF",
                str(error)
            )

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
                font-size: 30px;
                font-weight: bold;
            }

            QLabel#titulo_panel {
                color: #FF9800;
                font-size: 15px;
                font-weight: bold;
                padding: 8px;
            }

            QFrame#panel {
                background-color: #242424;
                border: 1px solid #383838;
                border-radius: 8px;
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

            QPushButton:disabled {
                background-color: #252525;
                color: #666666;
            }

            QPushButton#principal {
                background-color: #FF9800;
                color: #181818;
            }

            QPushButton#principal:hover {
                background-color: #FFB74D;
            }

            QPushButton#peligro {
                background-color: #9E2929;
                color: white;
            }

            QPushButton#peligro:hover {
                background-color: #C03939;
            }

            QListWidget {
                background-color: #202020;
                border: 1px solid #383838;
                border-radius: 6px;
            }

            QListWidget::item {
                background-color: #303030;
                border: 1px solid #444444;
                border-radius: 5px;
                padding: 6px;
            }

            QListWidget::item:selected {
                background-color: #60431D;
                border: 2px solid #FF9800;
            }

            QComboBox, QSpinBox {
                background-color: #303030;
                border: 1px solid #505050;
                border-radius: 5px;
                padding: 8px;
                min-width: 80px;
            }

            QGraphicsView {
                border: 1px solid #444444;
                border-radius: 6px;
            }

            QSplitter::handle {
                background-color: #383838;
                width: 5px;
            }
        """)

    # ==========================================
    # OBTENER IMAGEN SELECCIONADA
    # ==========================================

    def obtener_imagen_seleccionada(self):

        for elemento in self.escena.selectedItems():

            if isinstance(
                elemento,
                ImagenEditable
            ):

                return elemento

        return None

    # ==========================================
    # MOSTRAR PROPIEDADES
    # ==========================================

    def actualizar_propiedades(self):

        elemento = (
            self.obtener_imagen_seleccionada()
        )

        disponible = elemento is not None
        hay_imagenes = (
            self.distribucion.total_imagenes() > 0
        )

        self.btn_rotar.setEnabled(disponible)
        self.btn_centrar.setEnabled(disponible)
        self.btn_duplicar.setEnabled(disponible)
        self.btn_medidas.setEnabled(disponible)
        self.btn_medida_todas.setEnabled(hay_imagenes)

        if elemento is None:

            self.lbl_propiedades.setText(
                "Selecciona una imagen para editarla"
            )

            return

        posicion = elemento.posicion

        self.lbl_propiedades.setText(
            f"Imagen {posicion.imagen_id}"
            f" | Ancho: {posicion.ancho / 10:.2f} cm"
            f" | Alto: {posicion.alto / 10:.2f} cm"
            f" | Rotación: {posicion.rotacion}°"
            f"\nX: {posicion.x / 10:.2f} cm"
            f" | Y: {posicion.y / 10:.2f} cm"
        )

    # ==========================================
    # RESTAURAR SELECCIÓN
    # ==========================================

    def seleccionar_posicion(self, posicion):

        self.escena.clearSelection()

        for elemento in self.escena.items():

            if isinstance(
                elemento,
                ImagenEditable
            ):

                if elemento.posicion is posicion:

                    elemento.setSelected(True)

                    break

    # ==========================================
    # ROTAR IMAGEN
    # ==========================================

    def rotar_imagen(self):

        elemento = (
            self.obtener_imagen_seleccionada()
        )

        if elemento is None:
            return

        posicion = elemento.posicion

        centro_x = (
            posicion.x + posicion.ancho / 2
        )

        centro_y = (
            posicion.y + posicion.alto / 2
        )

        posicion.rotacion = (
            posicion.rotacion + 90
        ) % 360

        posicion.ancho, posicion.alto = (
            posicion.alto,
            posicion.ancho
        )

        posicion.x = (
            centro_x - posicion.ancho / 2
        )

        posicion.y = (
            centro_y - posicion.alto / 2
        )

        self.distribucion.limitar_posicion(
            posicion
        )

        self.actualizar_vista()

        self.seleccionar_posicion(
            posicion
        )

    # ==========================================
    # CENTRAR IMAGEN
    # ==========================================

    def centrar_imagen(self):

        elemento = (
            self.obtener_imagen_seleccionada()
        )

        if elemento is None:
            return

        posicion = elemento.posicion

        ancho, alto = (
            self.distribucion
            .configuracion.dimensiones()
        )

        posicion.x = (
            ancho - posicion.ancho
        ) / 2

        posicion.y = (
            alto - posicion.alto
        ) / 2

        self.distribucion.limitar_posicion(
            posicion
        )

        elemento.setPos(
            posicion.x,
            posicion.y
        )

        self.actualizar_propiedades()

    # ==========================================
    # DUPLICAR IMAGEN
    # ==========================================

    def duplicar_imagen(self):

        elemento = (
            self.obtener_imagen_seleccionada()
        )

        if elemento is None:
            return

        hoja = self.distribucion.obtener_hoja(
            self.hoja_actual
        )

        if hoja is None:
            return

        original = elemento.posicion

        copia = replace(
            original,
            x=original.x + 5,
            y=original.y + 5
        )

        self.distribucion.limitar_posicion(
            copia
        )

        hoja.imagenes.append(
            copia.imagen_id
        )

        hoja.posiciones_manuales.append(
            copia
        )

        self.actualizar_hojas()

        self.seleccionar_posicion(
            copia
        )

    # ==========================================
    # MEDIDAS EXACTAS
    # ==========================================

    def modificar_medidas(self):

        elemento = (
            self.obtener_imagen_seleccionada()
        )

        if elemento is None:
            return

        posicion = elemento.posicion

        proporcion = (
            posicion.ancho / posicion.alto
        )

        dialogo = QDialog(self)

        dialogo.setWindowTitle(
            "Medidas de la imagen"
        )

        dialogo.resize(350, 220)

        layout = QVBoxLayout(dialogo)

        layout.addWidget(
            QLabel(
                f"Imagen {posicion.imagen_id}"
            )
        )

        ancho_spin = QDoubleSpinBox()

        ancho_spin.setRange(0.1, 100)
        ancho_spin.setDecimals(2)
        ancho_spin.setSuffix(" cm")

        ancho_spin.setValue(
            posicion.ancho / 10
        )

        alto_spin = QDoubleSpinBox()

        alto_spin.setRange(0.1, 100)
        alto_spin.setDecimals(2)
        alto_spin.setSuffix(" cm")

        alto_spin.setValue(
            posicion.alto / 10
        )

        mantener_check = QCheckBox(
            "Mantener proporción original"
        )
        mantener_check.setChecked(False)

        def actualizar_alto(valor):
            if not mantener_check.isChecked():
                return

            alto_spin.blockSignals(True)

            alto_spin.setValue(
                valor / proporcion
            )

            alto_spin.blockSignals(False)

        def actualizar_ancho(valor):
            if not mantener_check.isChecked():
                return

            ancho_spin.blockSignals(True)

            ancho_spin.setValue(
                valor * proporcion
            )

            ancho_spin.blockSignals(False)

        ancho_spin.valueChanged.connect(
            actualizar_alto
        )

        alto_spin.valueChanged.connect(
            actualizar_ancho
        )

        layout.addWidget(
            QLabel("Ancho:")
        )

        layout.addWidget(ancho_spin)

        layout.addWidget(
            QLabel("Alto proporcional:")
        )

        layout.addWidget(alto_spin)
        layout.addWidget(mantener_check)

        boton = QPushButton(
            "Aplicar medidas"
        )

        boton.setObjectName(
            "principal"
        )

        boton.clicked.connect(
            dialogo.accept
        )

        layout.addWidget(boton)

        if dialogo.exec() != (
            QDialog.DialogCode.Accepted
        ):
            return

        nuevo_ancho = (
            ancho_spin.value() * 10
        )

        nuevo_alto = alto_spin.value() * 10

        if mantener_check.isChecked():
            nuevo_alto = nuevo_ancho / proporcion

        ancho_papel, alto_papel = (
            self.distribucion
            .configuracion.dimensiones()
        )

        margen = (
            self.distribucion
            .configuracion.margen
        )

        if (
            nuevo_ancho > ancho_papel - 2 * margen
            or
            nuevo_alto > alto_papel - 2 * margen
        ):

            QMessageBox.warning(
                self,
                "Medidas incorrectas",
                "La imagen supera el área "
                "disponible de impresión."
            )

            return

        posicion.ancho = nuevo_ancho
        posicion.alto = nuevo_alto

        self.distribucion.limitar_posicion(
            posicion
        )

        self.actualizar_vista()

        self.seleccionar_posicion(
            posicion
        )

    # ==========================================
    # MEDIDA COMÚN PARA TODAS LAS IMÁGENES
    # ==========================================

    def modificar_medidas_todas(self):

        if self.distribucion.total_imagenes() == 0:
            return

        dialogo = QDialog(self)
        dialogo.setWindowTitle(
            "Medida común"
        )
        dialogo.resize(350, 180)

        layout = QVBoxLayout(dialogo)

        layout.addWidget(
            QLabel(
                "Medida exacta para todas las "
                "imágenes de todas las hojas:"
            )
        )

        ancho_spin = QDoubleSpinBox()
        ancho_spin.setRange(0.1, 100)
        ancho_spin.setDecimals(1)
        ancho_spin.setSuffix(" cm")
        ancho_spin.setValue(
            self.spin_medida_ancho.value()
        )

        alto_spin = QDoubleSpinBox()
        alto_spin.setRange(0.1, 100)
        alto_spin.setDecimals(1)
        alto_spin.setSuffix(" cm")
        alto_spin.setValue(
            self.spin_medida_alto.value()
        )

        layout.addWidget(QLabel("Ancho exacto:"))
        layout.addWidget(ancho_spin)
        layout.addWidget(QLabel("Alto exacto:"))
        layout.addWidget(alto_spin)

        mantener_check = QCheckBox(
            "Mantener proporción original"
        )
        mantener_check.setChecked(False)
        layout.addWidget(mantener_check)

        boton = QPushButton("Aplicar a todas")
        boton.setObjectName("principal")
        boton.clicked.connect(dialogo.accept)
        layout.addWidget(boton)

        if dialogo.exec() != QDialog.DialogCode.Accepted:
            return

        ancho = ancho_spin.value() * 10
        alto = alto_spin.value() * 10

        try:
            self.distribucion.aplicar_medida_a_todas(
                self.gestor_imagenes,
                ancho,
                alto,
                incluir_todas_las_hojas=True,
                mantener_proporcion=(
                    mantener_check.isChecked()
                )
            )
        except ValueError as error:
            QMessageBox.warning(
                self,
                "Medida incorrecta",
                str(error)
            )
            return

        self.combo_distribucion.setCurrentText(
            "Medida exacta"
        )
        self.spin_medida_ancho.setValue(
            ancho_spin.value()
        )
        self.spin_medida_alto.setValue(
            alto_spin.value()
        )
        self.actualizar_hojas()
        self.actualizar_vista()

    # ==========================================
    # RESTAURAR ACOMODO AUTOMÁTICO
    # ==========================================

    def restaurar_automatico(self):

        self.distribucion.restaurar_distribucion(
            self.hoja_actual
        )

        self.actualizar_vista()