import json

from pathlib import Path


class GestorCostos:

    def __init__(self):

        self.ruta = (
            Path(__file__).resolve().parent.parent
            / "Configuracion"
            / "costos_impresion.json"
        )

        self.datos = self.cargar()

    # ==========================================
    # CARGAR CONFIGURACION
    # ==========================================

    def cargar(self):

        if not self.ruta.exists():

            raise FileNotFoundError(
                "No se encontro el archivo "
                "costos_impresion.json"
            )

        with open(
            self.ruta,
            "r",
            encoding="utf-8"
        ) as archivo:

            return json.load(archivo)

    # ==========================================
    # GUARDAR CONFIGURACION
    # ==========================================

    def guardar(self):

        self.ruta.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with open(
            self.ruta,
            "w",
            encoding="utf-8"
        ) as archivo:

            json.dump(
                self.datos,
                archivo,
                indent=4,
                ensure_ascii=False
            )

    # ==========================================
    # COSTO DE PAPEL
    # ==========================================

    def costo_papel(self):

        papel = self.datos["papel"]

        return (
            papel["precio_paquete"]
            / papel["hojas_paquete"]
        )

    # ==========================================
    # COSTO DE TINTA POR CANAL
    # ==========================================

    def costo_tinta(
        self,
        color,
        cobertura
    ):

        tinta = self.datos["tintas"][color]

        rendimiento = (
            tinta["rendimiento_referencia"]
        )

        referencia = (
            self.datos["cobertura_referencia"]
        )

        costo_referencia = (
            tinta["precio"] / rendimiento
        )

        factor = (
            self.datos["factor_consumo"]
        )

        return (
            costo_referencia
            * cobertura / referencia
            * factor
        )