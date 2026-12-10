from PySide6.QtWidgets import (
    QGraphicsItem,
    QGraphicsObject
)

from PySide6.QtCore import (
    Qt,
    QRectF,
    QPointF
)

from PySide6.QtGui import (
    QPen,
    QColor,
    QBrush
)


class ImagenEditable(QGraphicsObject):

    def __init__(
        self,
        pixmap,
        posicion,
        distribucion,
        callback=None
    ):

        super().__init__()

        self.pixmap = pixmap
        self.posicion = posicion
        self.distribucion = distribucion
        self.callback = callback

        self.redimensionando = False

        self.tamano_control = 3.0

        self.ancho = posicion.ancho
        self.alto = posicion.alto

        self.setFlags(
            QGraphicsItem.GraphicsItemFlag.ItemIsMovable
            |
            QGraphicsItem.GraphicsItemFlag.ItemIsSelectable
            |
            QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges
        )

        self.setAcceptHoverEvents(True)

        self.setPos(
            posicion.x,
            posicion.y
        )

    # ==========================================
    # DIMENSIONES
    # ==========================================

    def boundingRect(self):

        margen = self.tamano_control

        return QRectF(
            -margen,
            -margen,
            self.ancho + margen * 2,
            self.alto + margen * 2
        )

    def rectangulo_imagen(self):

        return QRectF(
            0,
            0,
            self.ancho,
            self.alto
        )

    def control_esquina(self):

        tamano = self.tamano_control

        return QRectF(
            self.ancho - tamano / 2,
            self.alto - tamano / 2,
            tamano,
            tamano
        )

    # ==========================================
    # DIBUJAR IMAGEN
    # ==========================================

    def paint(self, painter, option, widget=None):

        painter.drawPixmap(
            self.rectangulo_imagen(),
            self.pixmap,
            QRectF(self.pixmap.rect())
        )

        if self.isSelected():

            lapiz = QPen(
                QColor("#1689FF")
            )

            lapiz.setWidthF(0.5)

            painter.setPen(lapiz)

            painter.setBrush(
                Qt.BrushStyle.NoBrush
            )

            painter.drawRect(
                self.rectangulo_imagen()
            )

            painter.setBrush(
                QBrush(QColor("#FFFFFF"))
            )

            painter.drawRect(
                self.control_esquina()
            )

    # ==========================================
    # LIMITAR MOVIMIENTO
    # ==========================================

    def itemChange(self, cambio, valor):

        if cambio == (
            QGraphicsItem.GraphicsItemChange
            .ItemPositionChange
        ):

            ancho_papel, alto_papel = (
                self.distribucion
                .configuracion.dimensiones()
            )

            margen = (
                self.distribucion
                .configuracion.margen
            )

            x = max(
                margen,
                min(
                    valor.x(),
                    ancho_papel - margen - self.ancho
                )
            )

            y = max(
                margen,
                min(
                    valor.y(),
                    alto_papel - margen - self.alto
                )
            )

            return QPointF(x, y)

        if cambio == (
            QGraphicsItem.GraphicsItemChange
            .ItemPositionHasChanged
        ):

            self.posicion.x = self.pos().x()
            self.posicion.y = self.pos().y()

        return super().itemChange(
            cambio,
            valor
        )

    # ==========================================
    # CURSOR DEL MOUSE
    # ==========================================

    def hoverMoveEvent(self, evento):

        if (
            self.isSelected()
            and self.control_esquina().contains(
                evento.pos()
            )
        ):

            self.setCursor(
                Qt.CursorShape.SizeFDiagCursor
            )

        else:

            self.setCursor(
                Qt.CursorShape.SizeAllCursor
            )

        super().hoverMoveEvent(evento)

    # ==========================================
    # PRESIONAR MOUSE
    # ==========================================

    def mousePressEvent(self, evento):

        if (
            evento.button() == Qt.MouseButton.LeftButton
            and self.isSelected()
            and self.control_esquina().contains(
                evento.pos()
            )
        ):

            self.redimensionando = True

            self.proporcion = (
                self.ancho / self.alto
            )

            evento.accept()

            return

        super().mousePressEvent(evento)

    # ==========================================
    # MOVER O REDIMENSIONAR
    # ==========================================

    def mouseMoveEvent(self, evento):

        if self.redimensionando:

            ancho_papel, alto_papel = (
                self.distribucion
                .configuracion.dimensiones()
            )

            margen = (
                self.distribucion
                .configuracion.margen
            )

            ancho_maximo = (
                ancho_papel
                - margen
                - self.pos().x()
            )

            alto_maximo = (
                alto_papel
                - margen
                - self.pos().y()
            )

            limite = min(
                ancho_maximo,
                alto_maximo * self.proporcion
            )

            nuevo_ancho = min(
                max(
                    5.0,
                    evento.pos().x()
                ),
                limite
            )

            if nuevo_ancho <= 0:
                return

            nuevo_alto = (
                nuevo_ancho / self.proporcion
            )

            self.prepareGeometryChange()

            self.ancho = nuevo_ancho
            self.alto = nuevo_alto

            self.posicion.ancho = nuevo_ancho
            self.posicion.alto = nuevo_alto

            self.update()

            evento.accept()

            return

        super().mouseMoveEvent(evento)

    # ==========================================
    # SOLTAR MOUSE
    # ==========================================

    def mouseReleaseEvent(self, evento):

        if self.redimensionando:

            self.redimensionando = False

            evento.accept()

        else:

            super().mouseReleaseEvent(evento)

        self.posicion.x = self.pos().x()
        self.posicion.y = self.pos().y()

        if self.callback:
            self.callback()