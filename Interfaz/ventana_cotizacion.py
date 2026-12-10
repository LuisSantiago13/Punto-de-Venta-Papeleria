from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
    QFrame
)

from PySide6.QtCore import Qt

from PySide6.QtGui import QColor


class VentanaCotizacion(QDialog):

    def __init__(
        self,
        resultado,
        parent=None
    ):

        super().__init__(parent)

        self.resultado = resultado

        self.setWindowTitle(
            "TIGRE PRINT - Cotizacion"
        )

        self.resize(1050, 600)

        self.crear_interfaz()
        self.aplicar_estilos()
        self.cargar_resultados()

    def crear_interfaz(self):

        layout = QVBoxLayout(self)

        layout.setContentsMargins(
            20, 20, 20, 20
        )

        titulo = QLabel(
            "ANALISIS DE TINTA Y COTIZACION"
        )

        titulo.setObjectName("titulo")

        layout.addWidget(titulo)

        layout.addWidget(
            QLabel(
                "Consumo estimado de tinta "
                "por cada hoja del documento."
            )
        )

        self.tabla = QTableWidget()

        self.tabla.setColumnCount(9)

        self.tabla.setHorizontalHeaderLabels([
            "Hoja",
            "Cian",
            "Magenta",
            "Amarillo",
            "Negro",
            "Costo tinta",
            "Produccion",
            "Precio venta",
            "Ganancia"
        ])

        self.tabla.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.tabla.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.tabla.verticalHeader().setVisible(
            False
        )

        self.tabla.setAlternatingRowColors(
            True
        )

        layout.addWidget(self.tabla)

        panel = QFrame()

        panel.setObjectName("panel")

        resumen = QVBoxLayout(panel)

        self.lbl_hojas = QLabel()
        self.lbl_copias = QLabel()
        self.lbl_costo = QLabel()
        self.lbl_ganancia = QLabel()
        self.lbl_total = QLabel()

        self.lbl_total.setObjectName(
            "total"
        )

        self.lbl_ganancia.setObjectName(
            "ganancia"
        )

        resumen.addWidget(self.lbl_hojas)
        resumen.addWidget(self.lbl_copias)
        resumen.addWidget(self.lbl_costo)
        resumen.addWidget(self.lbl_ganancia)
        resumen.addWidget(self.lbl_total)

        layout.addWidget(panel)

        botones = QHBoxLayout()

        botones.addStretch()

        btn_cerrar = QPushButton(
            "Cerrar cotizacion"
        )

        btn_cerrar.clicked.connect(
            self.accept
        )

        botones.addWidget(btn_cerrar)

        layout.addLayout(botones)

    def cargar_resultados(self):

        hojas = self.resultado["hojas"]

        self.tabla.setRowCount(
            len(hojas)
        )

        for fila, hoja in enumerate(hojas):

            cobertura = hoja["cobertura"]

            valores = [
                str(hoja["hoja"]),
                f"{cobertura['cian']:.2f}%",
                f"{cobertura['magenta']:.2f}%",
                f"{cobertura['amarillo']:.2f}%",
                f"{cobertura['negro']:.2f}%",
                f"${hoja['costo_tinta']:.2f}",
                f"${hoja['costo_produccion']:.2f}",
                f"${hoja['precio_venta']:.2f}",
                f"${hoja['ganancia']:.2f}"
            ]

            colores = {
                1: "#00BCD4",
                2: "#FF4081",
                3: "#FFEB3B",
                7: "#FF9800",
                8: "#4CAF50"
            }

            for columna, valor in enumerate(
                valores
            ):

                item = QTableWidgetItem(
                    valor
                )

                item.setTextAlignment(
                    Qt.AlignmentFlag.AlignCenter
                )

                if columna in colores:

                    item.setForeground(
                        QColor(
                            colores[columna]
                        )
                    )

                self.tabla.setItem(
                    fila,
                    columna,
                    item
                )

            self.tabla.setRowHeight(
                fila,
                40
            )

        self.lbl_hojas.setText(
            f"Total de hojas: "
            f"{self.resultado['total_hojas']}"
        )

        self.lbl_copias.setText(
            f"Copias: "
            f"{self.resultado['copias']}"
        )

        self.lbl_costo.setText(
            f"Costo estimado de produccion: "
            f"${self.resultado['costo_total']:.2f}"
        )

        self.lbl_ganancia.setText(
            f"Ganancia estimada: "
            f"${self.resultado['ganancia_total']:.2f}"
        )

        self.lbl_total.setText(
            f"TOTAL A COBRAR: "
            f"${self.resultado['precio_total']:.2f} MXN"
        )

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
                font-size: 25px;
                font-weight: bold;
            }

            QLabel#total {
                color: #FF9800;
                font-size: 28px;
                font-weight: bold;
                padding: 10px;
            }

            QLabel#ganancia {
                color: #4CAF50;
                font-size: 17px;
                font-weight: bold;
            }

            QFrame#panel {
                background-color: #242424;
                border: 1px solid #444444;
                border-radius: 8px;
                padding: 10px;
            }

            QTableWidget {
                background-color: #242424;
                alternate-background-color: #303030;
                gridline-color: #444444;
                border: 1px solid #444444;
            }

            QHeaderView::section {
                background-color: #383838;
                color: #FF9800;
                font-weight: bold;
                padding: 10px;
                border: none;
            }

            QPushButton {
                background-color: #FF9800;
                color: #181818;
                border: none;
                border-radius: 6px;
                padding: 12px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #FFB74D;
            }
        """)