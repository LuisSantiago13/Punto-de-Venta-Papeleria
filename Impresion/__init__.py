from PySide6.QtWidgets import (
    QDialog,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QComboBox,
    QFrame,
    QMessageBox
)

from PySide6.QtPrintSupport import QPrintDialog

from Impresion.gestor_impresoras import (
    GestorImpresoras
)


class VentanaImpresion(QDialog):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.gestor = GestorImpresoras()

        self.impresora = None

        self.setWindowTitle(
            "TIGRE PRINT - Configuración de impresión"
        )

        self.resize(650, 480)

        self.crear_interfaz()
        self.aplicar_estilos()
        self.actualizar_impresoras()

    # ==========================================
    # INTERFAZ
    # ==========================================

    def crear_interfaz(self):

        layout = QVBoxLayout(self)

        layout.setContentsMargins(
            20, 20, 20, 20
        )

        titulo = QLabel("CONFIGURACIÓN DE IMPRESIÓN")

        titulo.setObjectName("titulo")

        layout.addWidget(titulo)

        layout.addWidget(
            QLabel(
                "Selecciona una impresora instalada "
                "en Windows."
            )
        )

        layout.addSpacing(15)

        layout.addWidget(
            QLabel("Impresoras disponibles:")
        )

        fila_impresoras = QHBoxLayout()

        self.combo_impresoras = QComboBox()

        self.combo_impresoras.currentTextChanged.connect(
            self.mostrar_informacion
        )

        self.btn_actualizar = QPushButton(
            "Actualizar"
        )

        self.btn_actualizar.clicked.connect(
            self.actualizar_impresoras
        )

        fila_impresoras.addWidget(
            self.combo_impresoras, 1
        )

        fila_impresoras.addWidget(
            self.btn_actualizar
        )

        layout.addLayout(fila_impresoras)

        self.lbl_total = QLabel()

        layout.addWidget(self.lbl_total)

        # ======================================
        # INFORMACIÓN DE LA IMPRESORA
        # ======================================

        panel = QFrame()

        panel.setObjectName("panel")

        panel_layout = QVBoxLayout(panel)

        titulo_panel = QLabel(
            "INFORMACIÓN DE LA IMPRESORA"
        )

        titulo_panel.setObjectName(
            "titulo_panel"
        )

        panel_layout.addWidget(titulo_panel)

        self.lbl_nombre = QLabel()
        self.lbl_modelo = QLabel()
        self.lbl_predeterminada = QLabel()
        self.lbl_color = QLabel()
        self.lbl_resolucion = QLabel()
        self.lbl_papeles = QLabel()

        for etiqueta in [
            self.lbl_nombre,
            self.lbl_modelo,
            self.lbl_predeterminada,
            self.lbl_color,
            self.lbl_resolucion,
            self.lbl_papeles
        ]:

            etiqueta.setWordWrap(True)

            panel_layout.addWidget(etiqueta)

        panel_layout.addStretch()

        layout.addWidget(panel, 1)

        # ======================================
        # BOTONES
        # ======================================

        botones = QHBoxLayout()

        self.btn_configurar = QPushButton(
            "Configurar impresora"
        )

        self.btn_configurar.setObjectName(
            "principal"
        )

        self.btn_configurar.clicked.connect(
            self.configurar_impresora
        )

        self.btn_cerrar = QPushButton(
            "Cerrar"
        )

        self.btn_cerrar.clicked.connect(
            self.close
        )

        botones.addStretch()

        botones.addWidget(
            self.btn_configurar
        )

        botones.addWidget(
            self.btn_cerrar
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

        self.lbl_total.setText(
            f"Impresoras detectadas: {len(impresoras)}"
        )

        self.btn_configurar.setEnabled(
            bool(impresoras)
        )

        self.mostrar_informacion(
            self.combo_impresoras.currentText()
        )

    # ==========================================
    # MOSTRAR CARACTERÍSTICAS
    # ==========================================

    def mostrar_informacion(self, nombre):

        self.impresora = None

        if not nombre:

            self.lbl_nombre.setText(
                "No hay impresoras disponibles."
            )

            self.lbl_modelo.clear()
            self.lbl_predeterminada.clear()
            self.lbl_color.clear()
            self.lbl_resolucion.clear()
            self.lbl_papeles.clear()

            self.btn_configurar.setEnabled(False)

            return

        try:

            datos = (
                self.gestor.obtener_informacion(
                    nombre
                )
            )

            self.btn_configurar.setEnabled(True)

            self.lbl_nombre.setText(
                f"Nombre: {datos['nombre']}"
            )

            self.lbl_modelo.setText(
                f"Modelo: "
                f"{datos['modelo'] or 'No informado'}"
            )

            predeterminada = (
                "Sí" if datos["predeterminada"]
                else "No"
            )

            self.lbl_predeterminada.setText(
                f"Predeterminada: {predeterminada}"
            )

            modos = []

            if datos["color"]:
                modos.append("Color")

            if datos["blanco_negro"]:
                modos.append("Escala de grises")

            self.lbl_color.setText(
                "Modos de impresión: "
                + (", ".join(modos) or "No informado")
            )

            resoluciones = ", ".join(
                f"{dpi} DPI"
                for dpi in datos["resoluciones"]
            )

            self.lbl_resolucion.setText(
                "Resoluciones: "
                + (resoluciones or "No informado")
            )

            papeles = ", ".join(
                datos["papeles"]
            )

            self.lbl_papeles.setText(
                "Papeles compatibles:\n"
                + (papeles or "No informado")
            )

        except Exception as error:

            self.lbl_nombre.setText(str(error))

            self.lbl_modelo.clear()
            self.lbl_predeterminada.clear()
            self.lbl_color.clear()
            self.lbl_resolucion.clear()
            self.lbl_papeles.clear()

            self.btn_configurar.setEnabled(False)

    # ==========================================
    # CONFIGURACIÓN ORIGINAL DE WINDOWS
    # ==========================================

    def configurar_impresora(self):

        nombre = (
            self.combo_impresoras.currentText()
        )

        if not nombre:
            return

        try:

            impresora = (
                self.gestor.crear_impresora(
                    nombre
                )
            )

            dialogo = QPrintDialog(
                impresora,
                self
            )

            if dialogo.exec() != (
                QDialog.DialogCode.Accepted
            ):
                return

            self.combo_impresoras.blockSignals(True)

            self.combo_impresoras.setCurrentText(
                impresora.printerName()
            )

            self.combo_impresoras.blockSignals(False)

            self.mostrar_informacion(
                impresora.printerName()
            )

            self.impresora = impresora

            QMessageBox.information(
                self,
                "Configuración correcta",
                "La impresora se configuró "
                "correctamente.\n\n"
                "Todavía no se enviará ningún "
                "documento a imprimir."
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Error de impresora",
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
                font-size: 24px;
                font-weight: bold;
            }

            QLabel#titulo_panel {
                color: #FF9800;
                font-size: 16px;
                font-weight: bold;
                padding: 6px;
            }

            QFrame#panel {
                background-color: #242424;
                border: 1px solid #444444;
                border-radius: 8px;
            }

            QComboBox {
                background-color: #303030;
                border: 1px solid #555555;
                border-radius: 6px;
                padding: 10px;
                min-height: 25px;
            }

            QComboBox QAbstractItemView {
                background-color: #303030;
                selection-background-color: #60431D;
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