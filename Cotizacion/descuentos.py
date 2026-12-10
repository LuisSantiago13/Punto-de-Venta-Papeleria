from decimal import Decimal


class GestorDescuentos:

    TARIFAS_BN = (
        (100, Decimal("0.50")),
        (80, Decimal("0.60")),
        (50, Decimal("0.70")),
        (30, Decimal("0.80")),
        (21, Decimal("0.90")),
        (1, Decimal("1.00"))
    )

    @classmethod
    def obtener_precio_bn(cls, cantidad):

        if cantidad < 1:
            return Decimal("0.00")

        for minimo, precio in cls.TARIFAS_BN:

            if cantidad >= minimo:
                return precio

        return Decimal("1.00")

    @classmethod
    def calcular_blanco_negro(cls, paginas, copias=1):

        if paginas < 0 or copias < 1:
            raise ValueError(
                "Cantidad de impresiones invalida."
            )

        cantidad = paginas * copias

        precio = cls.obtener_precio_bn(
            cantidad
        )

        total = precio * cantidad

        precio_normal = Decimal("1.00")

        ahorro = (
            precio_normal * cantidad
        ) - total

        return {
            "paginas": paginas,
            "copias": copias,
            "cantidad": cantidad,
            "precio_unitario": float(precio),
            "precio_total": float(total),
            "ahorro": float(ahorro)
        }