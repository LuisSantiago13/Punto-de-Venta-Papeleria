import numpy as np

from PIL import Image, ImageOps


class AnalizadorCobertura:

    def __init__(self, dpi=100):

        self.dpi = dpi

    # ==========================================
    # CONVERTIR MILIMETROS A PIXELES
    # ==========================================

    def mm_a_pixeles(self, milimetros):

        return round(
            milimetros / 25.4 * self.dpi
        )

    # ==========================================
    # RECONSTRUIR HOJA COMPLETA
    # ==========================================

    def generar_hoja(
        self,
        hoja,
        gestor_imagenes,
        distribucion
    ):

        ancho_mm, alto_mm = (
            distribucion.configuracion.dimensiones()
        )

        ancho_px = self.mm_a_pixeles(ancho_mm)
        alto_px = self.mm_a_pixeles(alto_mm)

        lienzo = Image.new(
            "RGB",
            (ancho_px, alto_px),
            "white"
        )

        posiciones = (
            distribucion.calcular_distribucion(
                hoja,
                gestor_imagenes
            )
        )

        for posicion in posiciones:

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

                ancho = max(
                    1,
                    self.mm_a_pixeles(
                        posicion.ancho
                    )
                )

                alto = max(
                    1,
                    self.mm_a_pixeles(
                        posicion.alto
                    )
                )

                imagen = imagen.resize(
                    (ancho, alto),
                    Image.Resampling.LANCZOS
                )

                x = self.mm_a_pixeles(
                    posicion.x
                )

                y = self.mm_a_pixeles(
                    posicion.y
                )

                # Fondo blanco, igual que el
                # motor de impresion actual.

                fondo = Image.new(
                    "RGB",
                    imagen.size,
                    "white"
                )

                fondo.paste(
                    imagen,
                    mask=imagen.getchannel("A")
                )

                lienzo.paste(
                    fondo,
                    (x, y)
                )

        return lienzo

    # ==========================================
    # ANALIZAR COBERTURA CMYK
    # ==========================================

    def analizar_imagen(
        self,
        imagen,
        blanco_negro=False
    ):

        if blanco_negro:

            imagen = imagen.convert("L")

            datos = np.asarray(
                imagen,
                dtype=np.float32
            ) / 255.0

            negro = 1.0 - datos

            return {
                "cian": 0.0,
                "magenta": 0.0,
                "amarillo": 0.0,
                "negro": float(
                    np.mean(negro) * 100
                ),
                "superficie_impresa": float(
                    np.mean(negro > 0.02) * 100
                ),
                "superficie_color": 0.0
            }

        imagen = imagen.convert("RGB")

        datos = np.asarray(
            imagen,
            dtype=np.float32
        ) / 255.0

        rojo = datos[:, :, 0]
        verde = datos[:, :, 1]
        azul = datos[:, :, 2]

        maximo = np.max(
            datos,
            axis=2
        )

        minimo = np.min(
            datos,
            axis=2
        )

        # Separacion CMYK teorica
        # con extraccion de negro.

        negro = 1.0 - maximo

        cian = np.maximum(
            0.0,
            1.0 - rojo - negro
        )

        magenta = np.maximum(
            0.0,
            1.0 - verde - negro
        )

        amarillo = np.maximum(
            0.0,
            1.0 - azul - negro
        )

        superficie_impresa = np.mean(
            minimo < 0.98
        ) * 100

        superficie_color = np.mean(
            (maximo - minimo) > 0.03
        ) * 100

        return {
            "cian": float(
                np.mean(cian) * 100
            ),
            "magenta": float(
                np.mean(magenta) * 100
            ),
            "amarillo": float(
                np.mean(amarillo) * 100
            ),
            "negro": float(
                np.mean(negro) * 100
            ),
            "superficie_impresa": float(
                superficie_impresa
            ),
            "superficie_color": float(
                superficie_color
            )
        }

    # ==========================================
    # ANALIZAR UNA HOJA
    # ==========================================

    def analizar_hoja(
        self,
        hoja,
        gestor_imagenes,
        distribucion,
        blanco_negro=False
    ):

        imagen = self.generar_hoja(
            hoja,
            gestor_imagenes,
            distribucion
        )

        resultado = self.analizar_imagen(
            imagen,
            blanco_negro
        )

        resultado["cobertura_total"] = sum([
            resultado["cian"],
            resultado["magenta"],
            resultado["amarillo"],
            resultado["negro"]
        ])

        return resultado