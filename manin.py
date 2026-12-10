import sys

from PySide6.QtWidgets import QApplication
from Interfaz.ventana_principal import VentanaPrincipal


def main():

    app = QApplication(sys.argv)

    app.setApplicationName("TIGRE PRINT")

    ventana = VentanaPrincipal()
    ventana.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()