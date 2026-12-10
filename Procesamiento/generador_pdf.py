from pathlib import Path

from PIL import Image, ImageOps

from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader


class GeneradorPDF:

    def __init__(
        self,
        gestor_imagenes,
        gestor_distribucion
    ):

        self.gestor_imagenes = gestor_imagenes

        self.gestor_distribucion = (
            gestor_distribucion
        )

    def generar(self, destino):

        destino = Path(destino)

        hojas = (
            self.gestor_distribucion
            .hojas_con_imagenes()
        )

        if not hojas:

            raise ValueError(
                "No existen hojas con imágenes."
            )

        ancho, alto = (
            self.gestor_distribucion
            .configuracion.dimensiones()
        )

        destino.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        documento = canvas.Canvas(
            str(destino),
            pagesize=(
                ancho * mm,
                alto * mm
            ),
            pageCompression=1
        )

        documento.setTitle("TIGRE PRINT")

        documento.setAuthor(
            "Papelería El Tigre"
        )

        for hoja in hojas:

            posiciones = (
                self.gestor_distribucion
                .calcular_distribucion(
                    hoja,
                    self.gestor_imagenes
                )
            )

            for posicion in posiciones:

                informacion = (
                    self.gestor_imagenes
                    .obtener_imagen(
                        posicion.imagen_id
                    )
                )

                if informacion is None:

                    raise ValueError(
                        "Imagen no encontrada."
                    )

                with Image.open(
                    informacion["ruta"]
                ) as original:

                    imagen = ImageOps.exif_transpose(
                        original
                    ).convert("RGBA")

                    # Fondo blanco para transparencias

                    fondo = Image.new(
                        "RGB",
                        imagen.size,
                        "white"
                    )

                    fondo.paste(
                        imagen,
                        mask=imagen.getchannel("A")
                    )

                    recurso = ImageReader(fondo)

                    # ReportLab utiliza coordenadas
                    # desde la parte inferior del papel.

                    posicion_y = (
                        alto
                        - posicion.y
                        - posicion.alto
                    )

                    documento.drawImage(
                        recurso,
                        posicion.x * mm,
                        posicion_y * mm,
                        width=posicion.ancho * mm,
                        height=posicion.alto * mm
                    )

            documento.showPage()

        documento.save()

        return str(destino.resolve())