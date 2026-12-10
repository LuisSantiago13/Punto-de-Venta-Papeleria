from pathlib import Path
from PIL import Image, ImageOps


class GestorImagenes:

    def __init__(self):
        self.imagenes = []
        self.siguiente_id = 1

    def agregar_imagenes(self, rutas):

        agregadas = 0
        errores = []

        for ruta in rutas:

            try:
                ruta = Path(ruta)

                with Image.open(ruta) as original:

                    imagen = ImageOps.exif_transpose(
                        original
                    )

                    ancho, alto = imagen.size

                    # Crear miniatura para la interfaz
                    miniatura = imagen.convert("RGBA")
                    miniatura.thumbnail((220, 160))

                    informacion = {
                        "id": self.siguiente_id,
                        "nombre": ruta.name,
                        "ruta": str(ruta.resolve()),
                        "ancho": ancho,
                        "alto": alto,
                        "miniatura": miniatura
                    }

                self.imagenes.append(informacion)

                self.siguiente_id += 1
                agregadas += 1

            except Exception as error:

                errores.append(
                    f"{ruta}: {error}"
                )

        return agregadas, errores

    def eliminar_imagenes(self, identificadores):

        self.imagenes = [
            imagen
            for imagen in self.imagenes
            if imagen["id"] not in identificadores
        ]

    def obtener_imagenes(self):
        return self.imagenes

    def obtener_imagen(self, identificador):

        for imagen in self.imagenes:

            if imagen["id"] == identificador:
                return imagen

        return None

    def limpiar(self):
        self.imagenes.clear()
        self.siguiente_id = 1

    def cantidad(self):
        return len(self.imagenes)