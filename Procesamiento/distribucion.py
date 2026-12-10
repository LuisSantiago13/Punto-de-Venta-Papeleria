from dataclasses import dataclass, field
from itertools import count


# ==========================================
# TAMAÑOS DE PAPEL EN MILÍMETROS
# ==========================================

TAMANOS_PAPEL = {
    "Carta": (215.9, 279.4),
    "Oficio": (215.9, 340),
    "Legal": (215.9, 355.6),
    "A4": (210, 297),
    "A3": (297, 420)
}


@dataclass
class ConfiguracionPapel:

    papel: str = "Carta"
    orientacion: str = "Vertical"
    margen: float = 7
    separacion: float = 3

    def dimensiones(self):

        ancho, alto = TAMANOS_PAPEL[self.papel]

        if self.orientacion == "Horizontal":
            ancho, alto = alto, ancho

        return ancho, alto


@dataclass
class Hoja:

    id: int
    imagenes: list = field(default_factory=list)
    posiciones_manuales: list = field(default_factory=list)


@dataclass
class PosicionImagen:

    imagen_id: int
    x: float
    y: float
    ancho: float
    alto: float
    rotacion: int = 0


# ==========================================
# ADMINISTRADOR DE HOJAS
# ==========================================

class GestorDistribucion:

    def __init__(self):

        self.hojas = []
        self.contador = count(1)

        self.configuracion = ConfiguracionPapel()

        self.crear_hoja()

    def crear_hoja(self):

        hoja = Hoja(id=next(self.contador))

        self.hojas.append(hoja)

        return hoja

    def obtener_hoja(self, indice):

        if 0 <= indice < len(self.hojas):
            return self.hojas[indice]

        return None

    def eliminar_hoja(self, indice):

        if not 0 <= indice < len(self.hojas):
            return

        self.hojas.pop(indice)

        if not self.hojas:
            self.crear_hoja()

    def asignar_imagenes(self, indice, imagenes):

        hoja = self.obtener_hoja(indice)

        if hoja is None:
            return

        cambio = False

        for imagen_id in imagenes:

            if imagen_id not in hoja.imagenes:

                hoja.imagenes.append(imagen_id)
                cambio = True

        if cambio:
            hoja.posiciones_manuales.clear()

    def quitar_imagenes(self, indice, imagenes):

        hoja = self.obtener_hoja(indice)

        if hoja is None:
            return

        hoja.imagenes = [
            imagen_id
            for imagen_id in hoja.imagenes
            if imagen_id not in imagenes
        ]

        hoja.posiciones_manuales.clear()

    def vaciar_hoja(self, indice):

        hoja = self.obtener_hoja(indice)

        if hoja is not None:

            hoja.imagenes.clear()
            hoja.posiciones_manuales.clear()

    def total_hojas(self):
        return len(self.hojas)

    def total_imagenes(self):

        return sum(
            len(hoja.imagenes)
            for hoja in self.hojas
        )

    def imagenes_asignadas(self):

        return {
            imagen_id
            for hoja in self.hojas
            for imagen_id in hoja.imagenes
        }

    def hojas_con_imagenes(self):

        return [
            hoja
            for hoja in self.hojas
            if hoja.imagenes
        ]

    def activar_edicion_manual(
        self,
        hoja,
        gestor_imagenes
    ):

        if not hoja.posiciones_manuales:

            hoja.posiciones_manuales = (
                self.calcular_distribucion(
                    hoja,
                    gestor_imagenes
                )
            )

        return hoja.posiciones_manuales

    def restaurar_distribucion(self, indice):

        hoja = self.obtener_hoja(indice)

        if hoja is not None:
            hoja.posiciones_manuales.clear()

    def limitar_posicion(self, posicion):

        ancho_papel, alto_papel = (
            self.configuracion.dimensiones()
        )

        margen = self.configuracion.margen

        ancho_util = ancho_papel - 2 * margen
        alto_util = alto_papel - 2 * margen

        escala = min(
            1.0,
            ancho_util / posicion.ancho,
            alto_util / posicion.alto
        )

        posicion.ancho *= escala
        posicion.alto *= escala

        posicion.x = max(
            margen,
            min(
                posicion.x,
                ancho_papel - margen - posicion.ancho
            )
        )

        posicion.y = max(
            margen,
            min(
                posicion.y,
                alto_papel - margen - posicion.alto
            )
        )


    # ======================================
    # DISTRIBUCIÓN AUTOMÁTICA
    # ======================================

    def calcular_distribucion(
        
        self,
        hoja,
        gestor_imagenes
    ):
        if hoja.posiciones_manuales:
            return hoja.posiciones_manuales

        imagenes = []

        for imagen_id in hoja.imagenes:

            imagen = gestor_imagenes.obtener_imagen(
                imagen_id
            )

            if imagen is None:

                raise ValueError(
                    f"No existe la imagen {imagen_id}"
                )

            imagenes.append(imagen)

        if not imagenes:
            return []

        ancho_papel, alto_papel = (
            self.configuracion.dimensiones()
        )

        margen = self.configuracion.margen
        separacion = self.configuracion.separacion

        ancho_util = ancho_papel - 2 * margen
        alto_util = alto_papel - 2 * margen

        cantidad = len(imagenes)

        mejor_distribucion = []
        mejor_area = -1

        # Probar diferentes cantidades de columnas
        # y seleccionar la que aproveche mejor el papel.

        for columnas in range(1, cantidad + 1):

            filas = (
                cantidad + columnas - 1
            ) // columnas

            ancho_celda = (
                ancho_util
                - (columnas - 1) * separacion
            ) / columnas

            alto_celda = (
                alto_util
                - (filas - 1) * separacion
            ) / filas

            if ancho_celda <= 0 or alto_celda <= 0:
                continue

            posiciones = []
            area_total = 0

            for indice, imagen in enumerate(imagenes):

                fila = indice // columnas
                columna = indice % columnas

                # Centrar la última fila si está incompleta

                cantidad_fila = min(
                    columnas,
                    cantidad - fila * columnas
                )

                ancho_fila = (
                    cantidad_fila * ancho_celda
                    + (cantidad_fila - 1) * separacion
                )

                inicio_x = (
                    margen
                    + (ancho_util - ancho_fila) / 2
                )

                x_celda = (
                    inicio_x
                    + columna * (
                        ancho_celda + separacion
                    )
                )

                y_celda = (
                    margen
                    + fila * (
                        alto_celda + separacion
                    )
                )

                ancho_original = imagen["ancho"]
                alto_original = imagen["alto"]

                escala = min(
                    ancho_celda / ancho_original,
                    alto_celda / alto_original
                )

                ancho_final = ancho_original * escala
                alto_final = alto_original * escala

                x = (
                    x_celda
                    + (ancho_celda - ancho_final) / 2
                )

                y = (
                    y_celda
                    + (alto_celda - alto_final) / 2
                )

                posiciones.append(
                    PosicionImagen(
                        imagen_id=imagen["id"],
                        x=x,
                        y=y,
                        ancho=ancho_final,
                        alto=alto_final
                    )
                )

                area_total += ancho_final * alto_final

            if area_total > mejor_area:

                mejor_area = area_total
                mejor_distribucion = posiciones

        if not mejor_distribucion:

            raise ValueError(
                "Las imágenes no caben con los "
                "márgenes y separación seleccionados."
            )

        return mejor_distribucion