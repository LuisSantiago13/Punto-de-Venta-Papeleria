import fitz
import numpy as np

from PIL import Image

from Procesamiento.analizador_cobertura import (
    AnalizadorCobertura
)


class AnalizadorPDF:

    def __init__(
        self,
        dpi=100,
        umbral_color=0.05,
        diferencia_color=15
    ):

        self.dpi = dpi

        self.umbral_color = umbral_color

        self.diferencia_color = diferencia_color

        self.analizador = AnalizadorCobertura(
            dpi=dpi
        )

    # ==========================================
    # CONVERTIR PAGINA A IMAGEN
    # ==========================================

    def renderizar_pagina(
        self,
        pagina,
        dpi=None
    ):

        if dpi is None:
            dpi = self.dpi

        pixmap = pagina.get_pixmap(
            dpi=dpi,
            colorspace=fitz.csRGB,
            alpha=False
        )

        imagen = Image.frombytes(
            "RGB",
            (pixmap.width, pixmap.height),
            pixmap.samples
        )

        return imagen

    # ==========================================
    # DETECTAR PRESENCIA DE COLOR
    # ==========================================

    def detectar_color(self, imagen):

        datos = np.asarray(
            imagen.convert("RGB"),
            dtype=np.int16
        )

        maximo = np.max(
            datos,
            axis=2
        )

        minimo = np.min(
            datos,
            axis=2
        )

        diferencia = maximo - minimo

        pixeles_color = (
            diferencia >= self.diferencia_color
        )

        porcentaje_color = float(
            np.mean(pixeles_color) * 100
        )

        tiene_color = (
            porcentaje_color >= self.umbral_color
        )

        return tiene_color, porcentaje_color

    # ==========================================
    # ANALIZAR PAGINA
    # ==========================================

    def analizar_pagina(
        self,
        pagina,
        modo="Automatico"
    ):

        modos_validos = {
            "Automatico",
            "Color",
            "Blanco y negro"
        }

        if modo not in modos_validos:

            raise ValueError(
                f"Modo invalido: {modo}"
            )

        imagen = self.renderizar_pagina(
            pagina
        )

        tiene_color, porcentaje_color = (
            self.detectar_color(imagen)
        )

        if modo == "Blanco y negro":

            blanco_negro = True

        elif modo == "Color":

            blanco_negro = False

        else:

            blanco_negro = not tiene_color

        cobertura = (
            self.analizador.analizar_imagen(
                imagen,
                blanco_negro=blanco_negro
            )
        )

        cobertura["cobertura_total"] = sum(
            cobertura[color]
            for color in (
                "cian",
                "magenta",
                "amarillo",
                "negro"
            )
        )

        return {
            "numero": pagina.number + 1,

            "tipo_original": (
                "Color"
                if tiene_color
                else "Blanco y negro"
            ),

            "modo_impresion": (
                "Blanco y negro"
                if blanco_negro
                else "Color"
            ),

            "porcentaje_color": porcentaje_color,

            "ancho_mm": (
                pagina.rect.width * 25.4 / 72
            ),

            "alto_mm": (
                pagina.rect.height * 25.4 / 72
            ),

            "cobertura": cobertura
        }

    # ==========================================
    # ANALIZAR DOCUMENTO COMPLETO
    # ==========================================

    def analizar_documento(
        self,
        ruta_pdf,
        modo="Automatico",
        callback=None,
        indices_paginas=None
    ):

        resultados = []

        with fitz.open(ruta_pdf) as documento:

            if documento.needs_pass:

                raise ValueError(
                    "El documento esta protegido."
                )

            total = documento.page_count

            indices = (
                indices_paginas
                if indices_paginas is not None
                else range(documento.page_count)
            )

            for indice in indices:

                pagina = documento[indice]

                resultado = self.analizar_pagina(
                    pagina,
                    modo
                )

                resultados.append(
                    resultado
                )

                if callback is not None:

                    callback(
                        indice + 1,
                        total
                    )

        cantidad_color = sum(
            pagina["modo_impresion"] == "Color"
            for pagina in resultados
        )

        cantidad_bn = (
            len(resultados)
            - cantidad_color
        )

        return {
            "total_paginas": len(resultados),
            "paginas_color": cantidad_color,
            "paginas_bn": cantidad_bn,
            "paginas": resultados
        }