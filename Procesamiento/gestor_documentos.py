import shutil
import uuid

from pathlib import Path

import fitz

from Procesamiento.conversor_office import (
    ConversorOffice
)


class GestorDocumentos:

    FORMATOS_COMPATIBLES = (
        ConversorOffice.FORMATOS_WORD
        | ConversorOffice.FORMATOS_EXCEL
        | ConversorOffice.FORMATOS_POWERPOINT
        | {".pdf"}
    )

    def __init__(self):

        self.documentos = []
        self.siguiente_id = 1

        self.conversor = ConversorOffice()

        self.carpeta_temporal = (
            Path(__file__).resolve().parent.parent
            / "temporales"
            / "documentos"
            / uuid.uuid4().hex
        )

        self.carpeta_temporal.mkdir(
            parents=True,
            exist_ok=True
        )

    # ==========================================
    # AGREGAR DOCUMENTO
    # ==========================================

    def agregar_documento(self, ruta):

        ruta = Path(ruta).resolve()

        if not ruta.is_file():

            raise FileNotFoundError(
                f"No existe: {ruta}"
            )

        extension = ruta.suffix.lower()

        if extension not in self.FORMATOS_COMPATIBLES:

            raise ValueError(
                f"Formato no compatible: {extension}"
            )

        identificador = self.siguiente_id

        ruta_pdf = (
            self.carpeta_temporal
            / f"{identificador}_{uuid.uuid4().hex}.pdf"
        )

        try:

            if extension == ".pdf":

                shutil.copy2(
                    ruta,
                    ruta_pdf
                )

            else:

                self.conversor.convertir(
                    ruta,
                    ruta_pdf
                )

            paginas = []

            with fitz.open(str(ruta_pdf)) as pdf:

                if pdf.needs_pass:

                    raise ValueError(
                        "El PDF esta protegido "
                        "con contrasena."
                    )

                if pdf.page_count == 0:

                    raise ValueError(
                        "El documento no contiene paginas."
                    )

                for indice, pagina in enumerate(pdf):

                    rectangulo = pagina.rect

                    paginas.append({
                        "numero": indice + 1,
                        "indice": indice,
                        "ancho_mm": (
                            rectangulo.width * 25.4 / 72
                        ),
                        "alto_mm": (
                            rectangulo.height * 25.4 / 72
                        )
                    })

            informacion = {
                "id": identificador,
                "nombre": ruta.name,
                "ruta_original": str(ruta),
                "ruta_pdf": str(ruta_pdf),
                "extension": extension,
                "cantidad_paginas": len(paginas),
                "paginas": paginas
            }

            self.documentos.append(
                informacion
            )

            self.siguiente_id += 1

            return informacion

        except Exception:

            ruta_pdf.unlink(
                missing_ok=True
            )

            raise

    # ==========================================
    # AGREGAR VARIOS DOCUMENTOS
    # ==========================================

    def agregar_documentos(self, rutas):

        agregados = []
        errores = []

        for ruta in rutas:

            try:

                documento = self.agregar_documento(
                    ruta
                )

                agregados.append(
                    documento
                )

            except Exception as error:

                errores.append({
                    "archivo": str(ruta),
                    "error": str(error)
                })

        return agregados, errores

    # ==========================================
    # CONSULTAR DOCUMENTOS
    # ==========================================

    def obtener_documentos(self):

        return self.documentos

    def obtener_documento(self, identificador):

        for documento in self.documentos:

            if documento["id"] == identificador:

                return documento

        return None

    def total_documentos(self):

        return len(
            self.documentos
        )

    def total_paginas(self):

        return sum(
            documento["cantidad_paginas"]
            for documento in self.documentos
        )

    # ==========================================
    # ELIMINAR DOCUMENTO
    # ==========================================

    def eliminar_documento(self, identificador):

        documento = self.obtener_documento(
            identificador
        )

        if documento is None:
            return

        Path(
            documento["ruta_pdf"]
        ).unlink(
            missing_ok=True
        )

        self.documentos.remove(
            documento
        )

    # ==========================================
    # LIMPIAR DOCUMENTOS
    # ==========================================

    def limpiar(self):

        for documento in list(self.documentos):

            self.eliminar_documento(
                documento["id"]
            )

        self.siguiente_id = 1

    def cerrar(self):

        self.limpiar()

        shutil.rmtree(
            self.carpeta_temporal,
            ignore_errors=True
        )