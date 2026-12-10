from Interfaz.ventana_documentos import (
    VentanaDocumentos
)
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QListWidget,
    QListWidgetItem,
    QFileDialog,
    QMessageBox,
    QAbstractItemView,
    QFrame,
    QSplitter
)

from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QImage, QPixmap, QIcon

from Procesamiento.imagenes import GestorImagenes
from Interfaz.ventana_distribucion import (
    VentanaDistribucion
)

class VentanaPrincipal(QMainWindow):

    def __init__(self):
        super().__init__()

        self.gestor = GestorImagenes()

        self.setWindowTitle(
            "TIGRE PRINT - Sistema de impresión"
        )

        self.resize(1250, 800)

        self.setAcceptDrops(True)

        self.crear_interfaz()
        self.aplicar_estilos()


    def abrir_documentos(self):

        ventana = VentanaDocumentos(self)

        ventana.exec()

    # ==========================================
    # INTERFAZ PRINCIPAL
    # ==========================================

    def crear_interfaz(self):

        central = QWidget()
        self.setCentralWidget(central)

        layout = QVBoxLayout(central)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        titulo = QLabel("TIGRE PRINT")
        titulo.setObjectName("titulo")

        subtitulo = QLabel(
            "PAPELERÍA EL TIGRE | "
            "Sistema automatizado de impresión"
        )

        subtitulo.setObjectName("subtitulo")

        layout.addWidget(titulo)
        layout.addWidget(subtitulo)

        # BOTONES

        botones = QHBoxLayout()

        self.btn_cargar = QPushButton(
            "Cargar imágenes"
        )

        self.btn_cargar.setObjectName("principal")

        self.btn_eliminar = QPushButton(
            "Eliminar seleccionadas"
        )

        self.btn_limpiar = QPushButton(
            "Limpiar todo"
        )

        self.btn_cargar.clicked.connect(
            self.cargar_imagenes
        )

        self.btn_eliminar.clicked.connect(
            self.eliminar_seleccionadas
        )

        self.btn_limpiar.clicked.connect(
            self.limpiar_imagenes
        )

        self.btn_distribucion = QPushButton(
            "Distribuir imágenes"
        )

        self.btn_distribucion.setObjectName(
            "principal"
        )

        self.btn_distribucion.clicked.connect(
            self.abrir_distribucion
        )

        botones.addWidget(self.btn_cargar)
        self.btn_documentos = QPushButton(
            "Cargar documentos"
        )

        self.btn_documentos.setObjectName(
            "principal"
        )

        self.btn_documentos.clicked.connect(
            self.abrir_documentos
        )

        botones.addWidget(
            self.btn_documentos
        )

        botones.addWidget(self.btn_eliminar)
        botones.addWidget(self.btn_limpiar)

        botones.addStretch()

        botones.addWidget(
            self.btn_distribucion
        )

        layout.addLayout(botones)

        # PANELES PRINCIPALES

        divisor = QSplitter(
            Qt.Orientation.Horizontal
        )

        # PANEL DE IMÁGENES

        panel_imagenes = QFrame()
        panel_imagenes.setObjectName("panel")

        layout_imagenes = QVBoxLayout(
            panel_imagenes
        )

        titulo_imagenes = QLabel(
            "IMÁGENES CARGADAS"
        )

        titulo_imagenes.setObjectName(
            "titulo_panel"
        )

        layout_imagenes.addWidget(
            titulo_imagenes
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

        self.lista_imagenes.setSelectionMode(
            QAbstractItemView.SelectionMode
            .ExtendedSelection
        )

        self.lista_imagenes.setIconSize(
            QSize(160, 120)
        )

        self.lista_imagenes.setGridSize(
            QSize(190, 175)
        )

        self.lista_imagenes.setSpacing(8)

        self.lista_imagenes.itemClicked.connect(
            self.mostrar_imagen
        )

        layout_imagenes.addWidget(
            self.lista_imagenes
        )

        self.lbl_cantidad = QLabel(
            "Total: 0 imágenes"
        )

        layout_imagenes.addWidget(
            self.lbl_cantidad
        )

        # PANEL DE VISTA PREVIA

        panel_vista = QFrame()
        panel_vista.setObjectName("panel")

        layout_vista = QVBoxLayout(
            panel_vista
        )

        titulo_vista = QLabel("VISTA PREVIA")

        titulo_vista.setObjectName(
            "titulo_panel"
        )

        layout_vista.addWidget(titulo_vista)

        self.vista_previa = QLabel(
            "Selecciona una imagen"
        )

        self.vista_previa.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.vista_previa.setMinimumSize(
            300, 350
        )

        self.vista_previa.setObjectName(
            "vista_previa"
        )

        layout_vista.addWidget(
            self.vista_previa, 1
        )

        self.lbl_informacion = QLabel(
            "Sin imagen seleccionada"
        )

        self.lbl_informacion.setWordWrap(True)

        layout_vista.addWidget(
            self.lbl_informacion
        )

        divisor.addWidget(panel_imagenes)
        divisor.addWidget(panel_vista)

        divisor.setSizes([700, 500])

        layout.addWidget(divisor, 1)

        self.statusBar().showMessage(
            "Sistema listo"
        )

    def abrir_distribucion(self):

        if self.gestor.cantidad() == 0:

            QMessageBox.information(
                self,
                "Sin imágenes",
                "Primero debes cargar las imágenes."
            )

            return

        ventana = VentanaDistribucion(
            self.gestor,
            self
        )

        ventana.exec()



    # ==========================================
    # CARGAR IMÁGENES
    # ==========================================

    def cargar_imagenes(self):

        rutas, _ = QFileDialog.getOpenFileNames(
            self,
            "Seleccionar imágenes",
            "",
            "Imágenes (*.jpg *.jpeg *.png "
            "*.bmp *.webp *.tif *.tiff)"
        )

        if rutas:
            self.procesar_archivos(rutas)

    def procesar_archivos(self, rutas):

        agregadas, errores = (
            self.gestor.agregar_imagenes(rutas)
        )

        self.actualizar_lista()

        self.statusBar().showMessage(
            f"{agregadas} imágenes agregadas"
        )

        if errores:

            QMessageBox.warning(
                self,
                "Archivos no procesados",
                "\n".join(errores)
            )

    # ==========================================
    # ACTUALIZAR LISTA
    # ==========================================

    def actualizar_lista(self):

        self.lista_imagenes.clear()

        for imagen in self.gestor.obtener_imagenes():

            miniatura = imagen["miniatura"]

            datos = miniatura.tobytes("raw", "RGBA")

            qimage = QImage(
                datos,
                miniatura.width,
                miniatura.height,
                miniatura.width * 4,
                QImage.Format.Format_RGBA8888
            ).copy()

            pixmap = QPixmap.fromImage(qimage)

            item = QListWidgetItem(
                QIcon(pixmap),
                f"Imagen {imagen['id']}\n"
                f"{imagen['nombre']}"
            )

            item.setData(
                Qt.ItemDataRole.UserRole,
                imagen["id"]
            )

            item.setToolTip(
                f"Archivo: {imagen['nombre']}\n"
                f"Resolución: {imagen['ancho']} x "
                f"{imagen['alto']} px"
            )

            self.lista_imagenes.addItem(item)

        self.lbl_cantidad.setText(
            f"Total: {self.gestor.cantidad()} imágenes"
        )

    # ==========================================
    # VISTA PREVIA
    # ==========================================

    def mostrar_imagen(self, item):

        identificador = item.data(
            Qt.ItemDataRole.UserRole
        )

        imagen = self.gestor.obtener_imagen(
            identificador
        )

        if imagen is None:
            return

        try:

            from PIL import Image, ImageOps

            with Image.open(imagen["ruta"]) as original:

                foto = ImageOps.exif_transpose(
                    original
                ).convert("RGBA")

                foto.thumbnail((
                    max(1, self.vista_previa.width() - 20),
                    max(1, self.vista_previa.height() - 20)
                ))

                datos = foto.tobytes("raw", "RGBA")

                qimage = QImage(
                    datos,
                    foto.width,
                    foto.height,
                    foto.width * 4,
                    QImage.Format.Format_RGBA8888
                ).copy()

            pixmap = QPixmap.fromImage(qimage)

            self.vista_previa.setPixmap(pixmap)

            self.lbl_informacion.setText(
                f"Imagen {imagen['id']}\n"
                f"Archivo: {imagen['nombre']}\n"
                f"Resolución: {imagen['ancho']} x "
                f"{imagen['alto']} píxeles"
            )

        except Exception as error:

            QMessageBox.warning(
                self,
                "Error de imagen",
                str(error)
            )

    # ==========================================
    # ELIMINAR IMÁGENES
    # ==========================================

    def eliminar_seleccionadas(self):

        seleccionadas = (
            self.lista_imagenes.selectedItems()
        )

        if not seleccionadas:
            return

        identificadores = [
            item.data(Qt.ItemDataRole.UserRole)
            for item in seleccionadas
        ]

        self.gestor.eliminar_imagenes(
            identificadores
        )

        self.actualizar_lista()
        self.limpiar_vista()

        self.statusBar().showMessage(
            "Imágenes eliminadas"
        )

    def limpiar_imagenes(self):

        if self.gestor.cantidad() == 0:
            return

        respuesta = QMessageBox.question(
            self,
            "Confirmar",
            "¿Deseas eliminar todas las imágenes?"
        )

        if respuesta == QMessageBox.StandardButton.Yes:

            self.gestor.limpiar()
            self.actualizar_lista()
            self.limpiar_vista()

            self.statusBar().showMessage(
                "Lista de imágenes vacía"
            )

    def limpiar_vista(self):

        self.vista_previa.clear()

        self.vista_previa.setText(
            "Selecciona una imagen"
        )

        self.lbl_informacion.setText(
            "Sin imagen seleccionada"
        )

    # ==========================================
    # ARRASTRAR Y SOLTAR ARCHIVOS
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
            self.procesar_archivos(rutas)

        evento.acceptProposedAction()

    # ==========================================
    # ESTILOS
    # ==========================================

    def aplicar_estilos(self):

        self.setStyleSheet("""
            QMainWindow, QWidget {
                background-color: #181818;
                color: #EEEEEE;
                font-family: Segoe UI;
                font-size: 13px;
            }

            QLabel#titulo {
                color: #FF9800;
                font-size: 36px;
                font-weight: bold;
            }

            QLabel#subtitulo {
                color: #AAAAAA;
                font-size: 14px;
            }

            QLabel#titulo_panel {
                font-size: 16px;
                font-weight: bold;
                color: #FF9800;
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
                padding: 12px 20px;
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

            QListWidget {
                background-color: #202020;
                border: none;
                border-radius: 6px;
            }

            QListWidget::item {
                background-color: #303030;
                border: 1px solid #444444;
                border-radius: 6px;
                padding: 5px;
            }

            QListWidget::item:selected {
                background-color: #60431D;
                border: 2px solid #FF9800;
            }

            QLabel#vista_previa {
                background-color: #111111;
                border: 1px solid #444444;
                border-radius: 6px;
            }

            QStatusBar {
                background-color: #222222;
                color: #AAAAAA;
            }

            QSplitter::handle {
                background-color: #383838;
                width: 5px;
            }
        """)