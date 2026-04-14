"""
Data models for HeituTexturePacker.
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional
from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPixmap


@dataclass
class TrimRect:
    """Trimmed rectangle after removing transparent pixels."""
    x: int = 0
    y: int = 0
    width: int = 0
    height: int = 0


@dataclass
class SpriteData:
    """Represents a single sprite/image."""
    id: str = ""
    path: str = ""
    original_width: int = 0
    original_height: int = 0
    trimmed: Optional[TrimRect] = None
    # Packed position
    packed_x: int = 0
    packed_y: int = 0
    packed_width: int = 0
    packed_height: int = 0
    rotated: bool = False

    _image: Optional[QImage] = field(default=None, repr=False)
    _thumbnail: Optional[QPixmap] = field(default=None, repr=False)

    @property
    def name(self) -> str:
        return Path(self.path).stem

    @property
    def filename(self) -> str:
        return Path(self.path).name

    def load_image(self) -> QImage:
        if self._image is None:
            self._image = QImage(self.path)
            if self._image.isNull():
                # Failed to load — create a small placeholder
                self._image = QImage(1, 1, QImage.Format.Format_ARGB32)
                self._image.fill(0)
                self.original_width = 0
                self.original_height = 0
            else:
                self.original_width = self._image.width()
                self.original_height = self._image.height()
        return self._image

    def get_thumbnail(self, size: int = 64) -> QPixmap:
        if self._thumbnail is None:
            img = self.load_image()
            pixmap = QPixmap.fromImage(img)
            self._thumbnail = pixmap.scaled(
                size, size,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        return self._thumbnail

    def get_trimmed_image(self) -> QImage:
        """Return the image with transparent borders trimmed."""
        img = self.load_image()
        if self.trimmed:
            return img.copy(self.trimmed.x, self.trimmed.y,
                          self.trimmed.width, self.trimmed.height)
        return img

    def calculate_trim(self) -> TrimRect:
        """Calculate the trim rect by finding non-transparent bounds. Uses raw bytes for speed."""
        img = self.load_image()
        if not img.hasAlphaChannel():
            self.trimmed = TrimRect(0, 0, img.width(), img.height())
            return self.trimmed

        # Convert to ARGB32 for consistent byte layout
        img32 = img.convertToFormat(QImage.Format.Format_ARGB32)
        w, h = img32.width(), img32.height()

        min_x, min_y = w, h
        max_x, max_y = -1, -1

        for y in range(h):
            # Get pointer to scanline as bytes
            ptr = img32.constScanLine(y)
            if ptr is None:
                continue
            # Each pixel is 4 bytes: B, G, R, A (on little-endian)
            line_bytes = bytes(ptr)
            for x in range(w):
                alpha = line_bytes[x * 4 + 3]
                if alpha > 0:
                    if x < min_x:
                        min_x = x
                    if x > max_x:
                        max_x = x
                    if y < min_y:
                        min_y = y
                    if y > max_y:
                        max_y = y

        if max_x < 0:
            # Fully transparent
            self.trimmed = TrimRect(0, 0, 1, 1)
        else:
            self.trimmed = TrimRect(min_x, min_y, max_x - min_x + 1, max_y - min_y + 1)

        return self.trimmed

    @property
    def effective_width(self) -> int:
        if self.trimmed:
            return self.trimmed.width
        return self.original_width

    @property
    def effective_height(self) -> int:
        if self.trimmed:
            return self.trimmed.height
        return self.original_height


@dataclass
class AtlasSettings:
    """Settings for atlas generation."""
    max_width: int = 4096
    max_height: int = 4096
    padding: int = 2
    extrude: int = 0
    allow_rotation: bool = False
    trim_sprites: bool = True
    power_of_two: bool = True
    force_square: bool = False
    border_padding: int = 0
    shape_padding: int = 2
    inner_padding: int = 0
    algorithm: str = "MaxRects"
    heuristic: str = "BestShortSideFit"
    output_format: str = "JSON (Hash)"
    image_format: str = "PNG"
    scale: float = 1.0
    premultiply_alpha: bool = False

    # Size constraint presets
    SIZE_PRESETS = [32, 64, 128, 256, 512, 1024, 2048, 4096, 8192, 16384]


@dataclass
class ProjectData:
    """Represents a full project that can be saved/loaded."""
    sprites: list = field(default_factory=list)
    settings: AtlasSettings = field(default_factory=AtlasSettings)
    output_path: str = ""
    output_name: str = "atlas"
