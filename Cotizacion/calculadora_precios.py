import math

from Procesamiento.analizador_cobertura import (
    AnalizadorCobertura
)

from Cotizacion.gestor_costos import (
    GestorCostos
)


class CalculadoraPrecios:

    def __init__(self):

        self.costos = GestorCostos()

        self.analizador = AnalizadorCobertura(
            dpi=self.costos.datos["dpi_analisis"]
        )

    # ==========================================
    # REDONDEAR PRECIO
    # ==========================================

    def redondear(self, precio):

        incremento = (
            self.costos.datos["redondeo"]
        )

        if incremento <= 0:

            return round(precio, 2)

        return round(
            math.ceil(
                precio / incremento
            ) * incremento,
            2
        )

    # ==========================================
    # CALCULAR PRECIO DE UNA HOJA
    # ==========================================

    def calcular_hoja(
        self,
        hoja,
        gestor_imagenes,
        distribucion,
        blanco_negro=False
    ):

        datos = self.costos.datos

        cobertura = (
            self.analizador.analizar_hoja(
                hoja,
                gestor_imagenes,
                distribucion,
                blanco_negro
            )
        )

        ancho, alto = (
            distribucion.configuracion.dimensiones()
        )

        # Factor de superficie respecto
        # a una hoja carta.

        factor_papel = (
            ancho * alto
        ) / (
            215.9 * 279.4
        )

        costos_tinta = {}

        for color in [
            "cian",
            "magenta",
            "amarillo",
            "negro"
        ]:

            costos_tinta[color] = (
                self.costos.costo_tinta(
                    color,
                    cobertura[color]
                ) * factor_papel
            )

        costo_tinta = sum(
            costos_tinta.values()
        )

        costo_papel = (
            self.costos.costo_papel()
            * factor_papel
        )

        costo_operativo = (
            datos["costo_operativo"]
        )

        costo_produccion = (
            costo_tinta
            + costo_papel
            + costo_operativo
        )

        margen = (
            datos["margen_ganancia"] / 100
        )

        if not 0 <= margen < 1:

            raise ValueError(
                "El margen de ganancia "
                "debe ser menor al 100%."
            )

        precio_por_costo = (
            costo_produccion
            / (1 - margen)
        )

        cobertura_cmy = sum([
            cobertura["cian"],
            cobertura["magenta"],
            cobertura["amarillo"]
        ])

        # ======================================
        # PRECIO COMERCIAL SEGUN COBERTURA
        # ======================================

        if blanco_negro:

            precio_minimo = (
                datos["precio_minimo_bn"]
            )

            precio_comercial = (
                precio_minimo
            )

        else:

            precio_minimo = (
                datos["precio_minimo_color"]
            )

            precio_hoja_completa = (
                datos.get(
                    "precio_hoja_completa_color",
                    datos["precio_referencia_color"]
                )
            )

            superficie_impresa = (
                cobertura.get(
                    "superficie_impresa",
                    100
                )
            )

            proporcion = max(
                0.0,
                min(
                    100.0,
                    superficie_impresa
                )
            ) / 100.0

            precio_comercial = (
                precio_minimo
                + (
                    precio_hoja_completa
                    - precio_minimo
                ) * proporcion
            )

        precio_comercial *= factor_papel

        precio_final = self.redondear(
            max(
                precio_minimo,
                precio_comercial,
                precio_por_costo
            )
        )

        return {
            "hoja": hoja.id,
            "cobertura": cobertura,
            "costos_tinta": costos_tinta,
            "costo_tinta": costo_tinta,
            "costo_papel": costo_papel,
            "costo_operativo": costo_operativo,
            "costo_produccion": costo_produccion,
            "precio_venta": precio_final,
            "ganancia": (
                precio_final
                - costo_produccion
            )
        }

    # ==========================================
    # CALCULAR PEDIDO COMPLETO
    # ==========================================

    def calcular_pedido(
        self,
        hojas,
        gestor_imagenes,
        distribucion,
        copias=1,
        blanco_negro=False
    ):

        if copias < 1:

            raise ValueError(
                "Debe existir al menos una copia."
            )

        resultados = []

        for hoja in hojas:

            resultado = self.calcular_hoja(
                hoja,
                gestor_imagenes,
                distribucion,
                blanco_negro
            )

            resultados.append(
                resultado
            )

        costo_total = sum(
            hoja["costo_produccion"]
            for hoja in resultados
        ) * copias

        precio_total = sum(
            hoja["precio_venta"]
            for hoja in resultados
        ) * copias

        return {
            "hojas": resultados,
            "cantidad_hojas": len(resultados),
            "copias": copias,
            "total_hojas": len(resultados) * copias,
            "costo_total": round(costo_total, 2),
            "precio_total": round(precio_total, 2),
            "ganancia_total": round(
                precio_total - costo_total,
                2
            )
        }