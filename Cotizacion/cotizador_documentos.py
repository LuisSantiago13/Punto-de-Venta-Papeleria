import math

from Cotizacion.gestor_costos import GestorCostos
from Cotizacion.descuentos import GestorDescuentos
from Procesamiento.analizador_pdf import AnalizadorPDF


class CotizadorDocumentos:

    def __init__(self):

        self.costos = GestorCostos()

        self.analizador = AnalizadorPDF(
            dpi=self.costos.datos["dpi_analisis"]
        )

    def redondear(self, precio):

        incremento = self.costos.datos["redondeo"]

        if incremento <= 0:
            return round(precio, 2)

        return round(
            math.ceil(precio / incremento) * incremento,
            2
        )

    # ==========================================
    # CALCULAR COSTO DE PRODUCCION
    # ==========================================

    def calcular_costo(self, pagina):

        cobertura = pagina["cobertura"]

        factor_papel = (
            pagina["ancho_mm"] * pagina["alto_mm"]
        ) / (215.9 * 279.4)

        costo_tinta = sum(
            self.costos.costo_tinta(
                color,
                cobertura[color]
            ) * factor_papel
            for color in [
                "cian",
                "magenta",
                "amarillo",
                "negro"
            ]
        )

        costo_papel = (
            self.costos.costo_papel()
            * factor_papel
        )

        costo_operativo = (
            self.costos.datos["costo_operativo"]
        )

        return (
            costo_tinta
            + costo_papel
            + costo_operativo
        )

    # ==========================================
    # CALCULAR PRECIO A COLOR
    # ==========================================

    def calcular_precio_color(self, pagina, costo):

        datos = self.costos.datos

        cobertura = pagina["cobertura"]

        cobertura_cmy = sum(
            cobertura[color]
            for color in [
                "cian",
                "magenta",
                "amarillo"
            ]
        )

        minimo = datos["precio_minimo_color"]

        referencia = datos["precio_referencia_color"]

        cobertura_referencia = (
            datos["cobertura_color_referencia"]
        )

        if cobertura_referencia <= 0:
            raise ValueError(
                "Cobertura de referencia invalida."
            )

        factor_papel = (
            pagina["ancho_mm"] * pagina["alto_mm"]
        ) / (215.9 * 279.4)

        precio_comercial = (
            minimo
            + (referencia - minimo)
            * cobertura_cmy
            / cobertura_referencia
        ) * factor_papel

        margen = datos["margen_ganancia"] / 100

        if not 0 <= margen < 1:
            raise ValueError(
                "Margen de ganancia invalido."
            )

        precio_por_costo = costo / (1 - margen)

        return self.redondear(
            max(
                minimo,
                precio_comercial,
                precio_por_costo
            )
        )

    # ==========================================
    # COTIZAR DOCUMENTOS
    # ==========================================

    def cotizar(
        self,
        documentos,
        modo="Automatico",
        copias=1,
        paginas_seleccionadas=None
    ):

        if copias < 1:
            raise ValueError(
                "Cantidad de copias invalida."
            )

        paginas = []
        documentos_cotizados = set()

        for documento in documentos:

            indices_documento = None

            if paginas_seleccionadas is not None:

                indices_documento = sorted({
                    indice
                    for identificador, indice in (
                        paginas_seleccionadas
                    )
                    if identificador == documento["id"]
                })

                if not indices_documento:
                    continue

                documentos_cotizados.add(documento["id"])

            analisis = (
                self.analizador.analizar_documento(
                    documento["ruta_pdf"],
                    modo=modo,
                    indices_paginas=indices_documento
                )
            )

            for pagina in analisis["paginas"]:

                pagina["documento"] = (
                    documento["nombre"]
                )

                pagina["documento_id"] = (
                    documento["id"]
                )

                pagina["costo_produccion"] = (
                    self.calcular_costo(pagina)
                )

                paginas.append(pagina)

        cantidad_bn = sum(
            pagina["modo_impresion"]
            == "Blanco y negro"
            for pagina in paginas
        ) * copias

        cantidad_color = sum(
            pagina["modo_impresion"] == "Color"
            for pagina in paginas
        ) * copias

        tarifa_bn = float(
            GestorDescuentos.obtener_precio_bn(
                cantidad_bn
            )
        )

        subtotal_bn = 0
        subtotal_color = 0
        costo_total = 0
        paginas_perdida = 0

        for pagina in paginas:

            costo = pagina["costo_produccion"]

            if pagina["modo_impresion"] == (
                "Blanco y negro"
            ):

                precio = tarifa_bn

                subtotal_bn += precio * copias

            else:

                precio = self.calcular_precio_color(
                    pagina,
                    costo
                )

                subtotal_color += precio * copias

            pagina["precio_venta"] = precio

            pagina["ganancia"] = precio - costo

            if precio < costo:
                paginas_perdida += copias

            costo_total += costo * copias

        total = subtotal_bn + subtotal_color

        return {
            "paginas": paginas,
            "documentos": (
                len(documentos_cotizados)
                if paginas_seleccionadas is not None
                else len(documentos)
            ),
            "copias": copias,
            "cantidad_bn": cantidad_bn,
            "cantidad_color": cantidad_color,
            "total_paginas": len(paginas) * copias,
            "tarifa_bn": tarifa_bn,
            "subtotal_bn": round(subtotal_bn, 2),
            "subtotal_color": round(subtotal_color, 2),
            "costo_total": round(costo_total, 2),
            "precio_total": round(total, 2),
            "ganancia_total": round(
                total - costo_total, 2
            ),
            "paginas_perdida": paginas_perdida
        }