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
    modo_distribucion: str = "Aprovechar huecos"
    medida_ancho: float = 100
    medida_alto: float = 150
    mantener_proporcion: bool = False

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

    def aplicar_medida_a_todas(
        self,
        gestor_imagenes,
        ancho,
        alto,
        incluir_todas_las_hojas=True,
        mantener_proporcion=False
    ):

        hojas = (
            self.hojas
            if incluir_todas_las_hojas
            else self.hojas[
                0:1
            ]
        )

        if ancho <= 0 or alto <= 0:
            raise ValueError(
                "El ancho y el alto deben ser mayores que cero."
            )

        ancho_papel, alto_papel = (
            self.configuracion.dimensiones()
        )

        margen = self.configuracion.margen

        if (
            ancho > ancho_papel - 2 * margen
            or
            alto > alto_papel - 2 * margen
        ):
            raise ValueError(
                "La medida supera el área disponible de impresión."
            )

        self.configuracion.modo_distribucion = "Medida exacta"
        self.configuracion.medida_ancho = ancho
        self.configuracion.medida_alto = alto
        self.configuracion.mantener_proporcion = mantener_proporcion

        hojas_originales = list(hojas)

        for hoja in hojas_originales:

            if not hoja.imagenes:
                continue

            pendientes = list(hoja.imagenes)
            hoja.posiciones_manuales.clear()
            hoja.imagenes = []
            hoja_actual = hoja

            while pendientes:

                mejor_cantidad = 0
                mejor_posiciones = None

                for cantidad in range(
                    1,
                    len(pendientes) + 1
                ):
                    hoja_actual.imagenes = pendientes[:cantidad]
                    hoja_actual.posiciones_manuales.clear()

                    try:
                        posiciones = self.calcular_distribucion(
                            hoja_actual,
                            gestor_imagenes
                        )
                        mejor_cantidad = cantidad
                        mejor_posiciones = posiciones
                    except ValueError:
                        break

                if mejor_cantidad == 0 or mejor_posiciones is None:
                    raise ValueError(
                        "Las medidas exactas no caben "
                        "ni siquiera en una hoja."
                    )

                hoja_actual.imagenes = pendientes[:mejor_cantidad]
                hoja_actual.posiciones_manuales = (
                    mejor_posiciones
                )

                for posicion in mejor_posiciones:
                    posicion.rotacion = 0

                pendientes = pendientes[mejor_cantidad:]

                if pendientes:
                    hoja_actual = self.crear_hoja()


    # ======================================
    # DISTRIBUCIÓN AUTOMÁTICA
    # ======================================

    def _calcular_aprovechando_huecos(
        self,
        imagenes,
        margen,
        separacion,
        ancho_util,
        alto_util
    ):
        cantidad = len(imagenes)
        mejor = None

        for columnas in range(1, cantidad + 1):
            filas = (cantidad + columnas - 1) // columnas

            ancho_celda = (
                ancho_util - (columnas - 1) * separacion
            ) / columnas
            alto_celda = (
                alto_util - (filas - 1) * separacion
            ) / filas

            if ancho_celda <= 0 or alto_celda <= 0:
                continue

            area_total = 0
            posiciones = []

            ancho_bloque = (
                ancho_celda * columnas
                + separacion * (columnas - 1)
            )
            alto_bloque = (
                alto_celda * filas
                + separacion * (filas - 1)
            )

            inicio_bloque_x = margen + (
                ancho_util - ancho_bloque
            ) / 2
            inicio_bloque_y = margen + (
                alto_util - alto_bloque
            ) / 2

            for indice, imagen in enumerate(imagenes):
                fila = indice // columnas
                columna = indice % columnas

                cantidad_fila = min(
                    columnas,
                    cantidad - fila * columnas
                )
                ancho_fila = (
                    cantidad_fila * ancho_celda
                    + (cantidad_fila - 1) * separacion
                )
                inicio_fila_x = margen + (
                    ancho_util - ancho_fila
                ) / 2

                mejor_orientacion = None
                mejor_area_imagen = -1

                for ancho_origen, alto_origen, rotacion in [
                    (imagen["ancho"], imagen["alto"], 0),
                    (imagen["alto"], imagen["ancho"], 90)
                ]:
                    escala = min(
                        ancho_celda / ancho_origen,
                        alto_celda / alto_origen
                    )
                    ancho_candidato = ancho_origen * escala
                    alto_candidato = alto_origen * escala
                    area_candidata = ancho_candidato * alto_candidato

                    if area_candidata > mejor_area_imagen:
                        mejor_area_imagen = area_candidata
                        mejor_orientacion = (
                            ancho_candidato,
                            alto_candidato,
                            rotacion
                        )

                ancho_final, alto_final, rotacion = (
                    mejor_orientacion
                )

                x_celda = inicio_fila_x + columna * (
                    ancho_celda + separacion
                )
                y_celda = inicio_bloque_y + fila * (
                    alto_celda + separacion
                )

                posiciones.append(
                    PosicionImagen(
                        imagen_id=imagen["id"],
                        x=x_celda + (ancho_celda - ancho_final) / 2,
                        y=y_celda + (alto_celda - alto_final) / 2,
                        ancho=ancho_final,
                        alto=alto_final,
                        rotacion=rotacion
                    )
                )
                area_total += ancho_final * alto_final

            candidato = (
                area_total,
                -abs(columnas - filas),
                posiciones
            )

            if mejor is None or candidato[:2] > mejor[:2]:
                mejor = candidato

        return mejor[2] if mejor else []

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

        if self.configuracion.modo_distribucion == (
            "Aprovechar huecos"
        ):

            posiciones = self._calcular_aprovechando_huecos(
                imagenes,
                margen,
                separacion,
                ancho_util,
                alto_util
            )

            if posiciones:
                return posiciones

        if self.configuracion.modo_distribucion == (
            "Medida exacta"
        ):

            ancho_objetivo = (
                self.configuracion.medida_ancho
            )
            alto_objetivo = (
                self.configuracion.medida_alto
            )

            posiciones = []

            mejor_configuracion = None

            for columnas in range(1, cantidad + 1):

                filas = (
                    cantidad + columnas - 1
                ) // columnas

                for separacion_grid in (
                    separacion,
                    0
                ):

                    ancho_grid = (
                        columnas * ancho_objetivo
                        + (columnas - 1) * separacion_grid
                    )

                    alto_grid = (
                        filas * alto_objetivo
                        + (filas - 1) * separacion_grid
                    )

                    if (
                        ancho_grid <= ancho_util
                        and
                        alto_grid <= alto_util
                    ):
                        candidato = (
                            -abs(columnas - filas),
                            columnas,
                            filas,
                            separacion_grid
                        )

                        if (
                            mejor_configuracion is None
                            or candidato[:3] > mejor_configuracion[:3]
                        ):
                            mejor_configuracion = candidato

            if mejor_configuracion is not None:

                columnas = mejor_configuracion[1]
                filas = mejor_configuracion[2]
                separacion_grid = mejor_configuracion[3]

                for indice, imagen in enumerate(imagenes):

                    fila = indice // columnas
                    columna = indice % columnas
                    cantidad_fila = min(
                        columnas,
                        cantidad - fila * columnas
                    )

                    ancho_fila = (
                        cantidad_fila * ancho_objetivo
                        + (cantidad_fila - 1) * separacion_grid
                    )

                    inicio_x = (
                        margen
                        + (ancho_util - ancho_fila) / 2
                    )

                    alto_grid = (
                        filas * alto_objetivo
                        + (filas - 1) * separacion_grid
                    )

                    inicio_y = (
                        margen
                        + (alto_util - alto_grid) / 2
                    )

                    ancho_final = ancho_objetivo
                    alto_final = alto_objetivo

                    if self.configuracion.mantener_proporcion:
                        proporcion = (
                            imagen["ancho"] / imagen["alto"]
                        )
                        ancho_final = ancho_objetivo
                        alto_final = ancho_final / proporcion

                        if alto_final > alto_objetivo:
                            alto_final = alto_objetivo
                            ancho_final = alto_final * proporcion

                    x_celda = (
                        inicio_x
                        + columna * (
                            ancho_objetivo + separacion_grid
                        )
                        + (ancho_objetivo - ancho_final) / 2
                    )

                    y_celda = (
                        inicio_y
                        + fila * (
                            alto_objetivo + separacion_grid
                        )
                        + (alto_objetivo - alto_final) / 2
                    )

                    posiciones.append(
                        PosicionImagen(
                            imagen_id=imagen["id"],
                            x=x_celda,
                            y=y_celda,
                            ancho=ancho_final,
                            alto=alto_final
                        )
                    )

                if posiciones:
                    return posiciones

            raise ValueError(
                "Las medidas exactas no caben con "
                "todas las imágenes en esta hoja."
            )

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