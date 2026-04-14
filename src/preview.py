"""
Atlas preview widget with zoom, pan, and checkerboard background.
Optimized checkerboard rendering via QPainter tiling.
"""

from PySide6.QtCore import Qt, QRectF, Signal
from PySide6.QtGui import (QImage, QPainter, QColor, QPixmap, QPen,
                            QWheelEvent, QBrush)
from PySide6.QtWidgets import (QGraphicsView, QGraphicsScene, QWidget,
                                QVBoxLayout, QHBoxLayout, QLabel, QSlider)

from .theme import COLORS


class CheckerboardItem:
    """Draws a checkerboard pattern as atlas background — fast QPainter version."""

    @staticmethod
    def create_checkerboard(width: int, height: int, cell_size: int = 16) -> QPixmap:
        if width <= 0 or height <= 0:
            return QPixmap()
        # Create a small 2x2 tile and let QPainter tile it
        tile = QPixmap(cell_size * 2, cell_size * 2)
        c1 = QColor(60, 60, 65)
        c2 = QColor(45, 45, 50)
        tp = QPainter(tile)
        tp.fillRect(0, 0, cell_size, cell_size, c1)
        tp.fillRect(cell_size, 0, cell_size, cell_size, c2)
        tp.fillRect(0, cell_size, cell_size, cell_size, c2)
        tp.fillRect(cell_size, cell_size, cell_size, cell_size, c1)
        tp.end()

        result = QPixmap(width, height)
        rp = QPainter(result)
        rp.drawTiledPixmap(0, 0, width, height, tile)
        rp.end()
        return result


class AtlasPreviewWidget(QGraphicsView):
    """Interactive preview of the packed atlas with zoom and pan."""

    zoom_changed = Signal(float)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._scene = QGraphicsScene(self)
        self.setScene(self._scene)

        self.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.ViewportAnchor.AnchorViewCenter)
        self.setViewportUpdateMode(QGraphicsView.ViewportUpdateMode.FullViewportUpdate)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        self.setBackgroundBrush(QBrush(QColor(COLORS['bg_dark'])))

        self._zoom = 1.0
        self._atlas_item = None
        self._checker_item = None
        self._border_items: list = []
        self._highlight_items: list = []
        self._atlas_width = 0
        self._atlas_height = 0
        self._welcome_text = None

        # Show welcome text on empty preview
        self._show_welcome()

    def _show_welcome(self):
        self._scene.clear()
        self._border_items = []
        self._highlight_items = []
        self._atlas_item = None
        font = self.font()
        font.setPointSize(14)
        self._welcome_text = self._scene.addText(
            "Drag & drop images here\nor use + Add to get started",
            font
        )
        self._welcome_text.setDefaultTextColor(QColor(COLORS['text_dim']))
        br = self._welcome_text.boundingRect()
        self._welcome_text.setPos(-br.width() / 2, -br.height() / 2)

    def set_atlas(self, image: QImage, sprite_rects: list = None):
        """Set the atlas image to display."""
        self._scene.clear()
        self._border_items = []
        self._highlight_items = []
        self._welcome_text = None

        if image is None or image.isNull():
            self._show_welcome()
            return

        self._atlas_width = image.width()
        self._atlas_height = image.height()

        # Checkerboard background (fast tiled)
        checker = CheckerboardItem.create_checkerboard(self._atlas_width, self._atlas_height)
        self._checker_item = self._scene.addPixmap(checker)

        # Atlas image
        pixmap = QPixmap.fromImage(image)
        self._atlas_item = self._scene.addPixmap(pixmap)

        # Atlas border
        pen = QPen(QColor(COLORS['accent']), 2)
        pen.setCosmetic(True)
        self._scene.addRect(0, 0, self._atlas_width, self._atlas_height, pen)

        # Sprite borders
        if sprite_rects:
            border_pen = QPen(QColor(COLORS['accent']), 1)
            border_pen.setCosmetic(True)
            border_pen.setStyle(Qt.PenStyle.DashLine)
            for name, x, y, w, h in sprite_rects:
                item = self._scene.addRect(x, y, w, h, border_pen)
                item.setToolTip(f"{name}\n{w} × {h}")
                self._border_items.append(item)

        self._scene.setSceneRect(-20, -20, self._atlas_width + 40, self._atlas_height + 40)
        self.fit_view()

    def highlight_sprite(self, name: str, x: int, y: int, w: int, h: int):
        """Highlight a specific sprite in the atlas."""
        for item in self._highlight_items:
            self._scene.removeItem(item)
        self._highlight_items.clear()

        pen = QPen(QColor(COLORS['accent_hover']), 2)
        pen.setCosmetic(True)
        brush = QBrush(QColor(233, 69, 96, 50))
        item = self._scene.addRect(x, y, w, h, pen, brush)
        self._highlight_items.append(item)

    def clear_highlight(self):
        for item in self._highlight_items:
            self._scene.removeItem(item)
        self._highlight_items.clear()

    def show_sprite_borders(self, show: bool):
        for item in self._border_items:
            item.setVisible(show)

    def fit_view(self):
        if self._atlas_item:
            rect = QRectF(0, 0, self._atlas_width, self._atlas_height).adjusted(-20, -20, 20, 20)
            self.fitInView(rect, Qt.AspectRatioMode.KeepAspectRatio)
            self._zoom = self.transform().m11()
            self.zoom_changed.emit(self._zoom)

    def set_zoom(self, factor: float):
        self.resetTransform()
        self.scale(factor, factor)
        self._zoom = factor
        self.zoom_changed.emit(self._zoom)

    def wheelEvent(self, event: QWheelEvent):
        factor = 1.15
        if event.angleDelta().y() > 0:
            self.scale(factor, factor)
            self._zoom *= factor
        else:
            self.scale(1.0 / factor, 1.0 / factor)
            self._zoom /= factor
        self.zoom_changed.emit(self._zoom)

    def get_zoom(self) -> float:
        return self._zoom

    def resizeEvent(self, event):
        super().resizeEvent(event)
        # Auto-fit when no atlas is loaded (welcome text)
        if self._welcome_text is not None:
            self.centerOn(0, 0)


class PreviewPanel(QWidget):
    """Panel containing the preview and zoom controls."""

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Preview view
        self.preview = AtlasPreviewWidget()
        layout.addWidget(self.preview, 1)

        # Bottom status/zoom bar
        bar = QWidget()
        bar.setMinimumHeight(32)
        bar.setMaximumHeight(40)
        bar.setStyleSheet(f"background-color: {COLORS['bg_medium']}; border-top: 1px solid {COLORS['border']};")
        bar_layout = QHBoxLayout(bar)
        bar_layout.setContentsMargins(12, 4, 12, 4)
        bar_layout.setSpacing(12)

        self.zoom_label = QLabel("100%")
        self.zoom_label.setStyleSheet(f"color: {COLORS['text_secondary']};")

        self.zoom_slider = QSlider(Qt.Orientation.Horizontal)
        self.zoom_slider.setMinimum(10)
        self.zoom_slider.setMaximum(500)
        self.zoom_slider.setValue(100)
        self.zoom_slider.setFixedWidth(150)

        self.size_label = QLabel("")
        self.size_label.setStyleSheet(f"color: {COLORS['text_secondary']};")

        self.info_label = QLabel("")
        self.info_label.setStyleSheet(f"color: {COLORS['text_secondary']};")

        bar_layout.addWidget(QLabel("Zoom:"))
        bar_layout.addWidget(self.zoom_slider)
        bar_layout.addWidget(self.zoom_label)
        bar_layout.addStretch()
        bar_layout.addWidget(self.size_label)
        bar_layout.addWidget(self.info_label)
        layout.addWidget(bar)

        # Connections
        self.zoom_slider.valueChanged.connect(self._on_slider_zoom)
        self.preview.zoom_changed.connect(self._on_zoom_changed)

    def _on_slider_zoom(self, value):
        factor = value / 100.0
        self.preview.set_zoom(factor)

    def _on_zoom_changed(self, zoom):
        pct = int(zoom * 100)
        self.zoom_label.setText(f"{pct}%")
        self.zoom_slider.blockSignals(True)
        self.zoom_slider.setValue(min(500, max(10, pct)))
        self.zoom_slider.blockSignals(False)

    def update_info(self, width: int, height: int, sprite_count: int, occupancy: float):
        self.size_label.setText(f"Atlas: {width} × {height}" if width > 0 else "")
        self.info_label.setText(
            f"Sprites: {sprite_count} | Occupancy: {occupancy:.1%}" if sprite_count > 0 else ""
        )
