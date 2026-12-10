from tkinter import Tk, filedialog

from Procesamiento.gestor_documentos import (
    GestorDocumentos
)

from Procesamiento.analizador_pdf import (
    AnalizadorPDF
)

from Cotizacion.descuentos import (
    GestorDescuentos
)


def mostrar_progreso(actual, total):

    print(
        f"Analizando pagina {actual}/{total}"
    )


def main():

    root = Tk()
    root.withdraw()

    rutas = filedialog.askopenfilenames(
        title="Seleccionar documentos",
        filetypes=[
            (
                "Documentos compatibles",
                "*.pdf *.doc *.docx *.docm "
                "*.xls *.xlsx *.xlsm "
                "*.ppt *.pptx *.pptm"
            ),
            ("PDF", "*.pdf"),
            ("Word", "*.doc *.docx"),
            ("Excel", "*.xls *.xlsx"),
            ("PowerPoint", "*.ppt *.pptx"),
            ("Todos los archivos", "*.*")
        ]
    )

    root.destroy()

    if not rutas:

        print("No se seleccionaron documentos.")
        return

    gestor = GestorDocumentos()

    analizador = AnalizadorPDF(
        dpi=100
    )

    total_color = 0
    total_bn = 0

    try:

        agregados, errores = (
            gestor.agregar_documentos(rutas)
        )

        for error in errores:

            print(
                f"ERROR: {error['archivo']}"
            )

            print(
                error["error"]
            )

        for documento in agregados:

            print("\n" + "=" * 60)

            print(
                f"Documento: {documento['nombre']}"
            )

            print(
                f"Paginas: "
                f"{documento['cantidad_paginas']}"
            )

            print(
                f"PDF temporal: "
                f"{documento['ruta_pdf']}"
            )

            resultado = (
                analizador.analizar_documento(
                    documento["ruta_pdf"],
                    modo="Automatico",
                    callback=mostrar_progreso
                )
            )

            total_color += resultado["paginas_color"]
            total_bn += resultado["paginas_bn"]

            for pagina in resultado["paginas"]:

                cobertura = pagina["cobertura"]

                print(
                    f"\nPagina {pagina['numero']}"
                )

                print(
                    f"Tipo: "
                    f"{pagina['modo_impresion']}"
                )

                print(
                    f"Cian: "
                    f"{cobertura['cian']:.2f}%"
                )

                print(
                    f"Magenta: "
                    f"{cobertura['magenta']:.2f}%"
                )

                print(
                    f"Amarillo: "
                    f"{cobertura['amarillo']:.2f}%"
                )

                print(
                    f"Negro: "
                    f"{cobertura['negro']:.2f}%"
                )

        cotizacion_bn = (
            GestorDescuentos.calcular_blanco_negro(
                total_bn,
                copias=1
            )
        )

        print("\n" + "=" * 60)

        print("RESUMEN GENERAL")

        print(
            f"Documentos: "
            f"{gestor.total_documentos()}"
        )

        print(
            f"Total de paginas: "
            f"{gestor.total_paginas()}"
        )

        print(
            f"Paginas a color: {total_color}"
        )

        print(
            f"Paginas blanco y negro: {total_bn}"
        )

        print(
            f"Precio unitario B/N: "
            f"${cotizacion_bn['precio_unitario']:.2f}"
        )

        print(
            f"Subtotal B/N: "
            f"${cotizacion_bn['precio_total']:.2f}"
        )

        print(
            f"Ahorro B/N: "
            f"${cotizacion_bn['ahorro']:.2f}"
        )

        print(
            "Cotizacion a color: "
            "pendiente de integrar."
        )

        input(
            "\nPresiona ENTER para finalizar..."
        )

    finally:

        gestor.cerrar()


if __name__ == "__main__":

    main()