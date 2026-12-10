from PIL import Image, ImageOps

from PySide6.QtPrintSupport import (
    QPrinter,
    QPrinterInfo
)

from PySide6.QtGui import (
    QPainter,
    QImage,
    QPageSize,
    QPageLayout
)

from PySide6.QtCore import (
    QSizeF,
    QRectF,
    QMarginsF
)


class GestorImpresoras:

    @staticmethod
    def obtener_impresoras():

        return sorted(
            QPrinterInfo.availablePrinterNames()
        )

    @staticmethod
    def obtener_predeterminada():

        return QPrinterInfo.defaultPrinterName()

    @staticmethod
    def crear_impresora(nombre, configuracion):

        if nombre not in QPrinterInfo.availablePrinterNames():

            raise ValueError(
                "La impresora ya no está disponible."
            )

        impresora = QPrinter(
            QPrinter.PrinterMode.HighResolution
        )

        impresora.setPrinterName(nombre)

        if not impresora.isValid():

            raise RuntimeError(
                "No se pudo inicializar la impresora."
            )

        ancho, alto = configuracion.dimensiones()

        papel = QPageSize(
            QSizeF(min(ancho, alto), max(ancho, alto)),
            QPageSize.Unit.Millimeter,
            configuracion.papel
        )

        orientacion = (
            QPageLayout.Orientation.Landscape
            if ancho > alto
            else QPageLayout.Orientation.Portrait
        )

        impresora.setPageSize(papel)

        impresora.setPageOrientation(orientacion)

        impresora.setFullPage(True)

        impresora.setDocName(
            "TIGRE PRINT - Pedido de impresión"
        )

        return impresora

    @staticmethod
    def imprimir(
        impresora,
        gestor_imagenes,
        distribucion,
        hojas,
        copias=1
    ):

        if not hojas:

            raise ValueError(
                "No hay hojas para imprimir."
            )

        ancho, alto = (
            distribucion.configuracion.dimensiones()
        )

        impresora.setFullPage(True)

        # Las copias serán controladas por Python.
        impresora.setCopyCount(1)

        layout = impresora.pageLayout()

        dimensiones = layout.fullRect(
            QPageLayout.Unit.Millimeter
        )

        if (
            abs(dimensiones.width() - ancho) > 1
            or
            abs(dimensiones.height() - alto) > 1
        ):

            raise ValueError(
                "El tamaño de papel de la impresora "
                "no coincide con el documento."
            )

        # Comprobar el área imprimible del controlador.

        margenes = layout.minimumMargins()

        layout.setMode(
            QPageLayout.Mode.StandardMode
        )

        layout.setMargins(margenes)

        area = layout.paintRect(
            QPageLayout.Unit.Millimeter
        )

        # Preparar las páginas antes de imprimir.

        paginas = []

        for hoja in hojas:

            posiciones = (
                distribucion.calcular_distribucion(
                    hoja,
                    gestor_imagenes
                )
            )

            pagina = []

            for posicion in posiciones:

                rectangulo = QRectF(
                    posicion.x,
                    posicion.y,
                    posicion.ancho,
                    posicion.alto
                )

                if not area.adjusted(
                    -0.1, -0.1, 0.1, 0.1
                ).contains(rectangulo):

                    raise ValueError(
                        f"La imagen {posicion.imagen_id} "
                        "está fuera del área imprimible. "
                        "Aumenta los márgenes del documento."
                    )

                informacion = (
                    gestor_imagenes.obtener_imagen(
                        posicion.imagen_id
                    )
                )

                if informacion is None:

                    raise ValueError(
                        f"No existe la imagen "
                        f"{posicion.imagen_id}"
                    )

                with Image.open(
                    informacion["ruta"]
                ) as original:

                    imagen = ImageOps.exif_transpose(
                        original
                    ).convert("RGBA")

                    if posicion.rotacion:

                        imagen = imagen.rotate(
                            -posicion.rotacion,
                            expand=True
                        )

                    fondo = Image.new(
                        "RGB",
                        imagen.size,
                        "white"
                    )

                    fondo.paste(
                        imagen,
                        mask=imagen.getchannel("A")
                    )

                    if impresora.colorMode() == (
                        QPrinter.ColorMode.GrayScale
                    ):

                        fondo = fondo.convert(
                            "L"
                        ).convert("RGB")

                    datos = fondo.tobytes()

                    imagen_qt = QImage(
                        datos,
                        fondo.width,
                        fondo.height,
                        fondo.width * 3,
                        QImage.Format.Format_RGB888
                    ).copy()

                pagina.append(
                    (rectangulo, imagen_qt)
                )

            paginas.append(pagina)

        # Iniciar impresión.

        pintor = QPainter()

        if not pintor.begin(impresora):

            raise RuntimeError(
                "No fue posible iniciar la impresión."
            )

        try:

            pintor.setRenderHint(
                QPainter.RenderHint.SmoothPixmapTransform,
                True
            )

            escala_x = (
                impresora.logicalDpiX() / 25.4
            )

            escala_y = (
                impresora.logicalDpiY() / 25.4
            )

            primera_pagina = True

            for _ in range(copias):

                for pagina in paginas:

                    if not primera_pagina:

                        if not impresora.newPage():

                            raise RuntimeError(
                                "No se pudo crear "
                                "la siguiente página."
                            )

                    primera_pagina = False

                    for rectangulo, imagen in pagina:

                        destino = QRectF(
                            rectangulo.x() * escala_x,
                            rectangulo.y() * escala_y,
                            rectangulo.width() * escala_x,
                            rectangulo.height() * escala_y
                        )

                        pintor.drawImage(
                            destino,
                            imagen
                        )

        except Exception:

            impresora.abort()

            raise

        finally:

            pintor.end()

        return len(paginas) * copias