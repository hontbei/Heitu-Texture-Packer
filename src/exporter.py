"""
Export functionality for HeituTexturePacker.
Supports JSON (Hash/Array), XML (generic/Unity/Cocos2d), CSS, and plain text.
"""

import json
import os
from xml.dom import minidom
from xml.etree import ElementTree as ET
from pathlib import Path

from PySide6.QtCore import QRect
from PySide6.QtGui import QImage, QPainter, QColor

from .models import SpriteData, AtlasSettings


class Exporter:
    """Exports packed atlas as image + data file."""

    FORMATS = [
        "JSON (Hash)",
        "JSON (Array)",
        "XML (Generic)",
        "XML (Cocos2d)",
        "XML (Unity)",
        "CSS",
        "Plain Text",
    ]

    IMAGE_FORMATS = ["PNG", "JPG", "BMP", "WEBP"]

    @staticmethod
    def export_atlas_image(sprites: list[SpriteData], atlas_width: int, atlas_height: int,
                           settings: AtlasSettings) -> QImage:
        """Render the packed sprites into an atlas image."""
        fmt = QImage.Format.Format_ARGB32 if settings.image_format == "PNG" else QImage.Format.Format_RGB32
        atlas = QImage(atlas_width, atlas_height, fmt)
        atlas.fill(QColor(0, 0, 0, 0) if settings.image_format == "PNG" else QColor(0, 0, 0))

        painter = QPainter(atlas)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

        for sprite in sprites:
            img = sprite.get_trimmed_image() if settings.trim_sprites else sprite.load_image()

            if sprite.rotated:
                # Rotate 90 degrees clockwise
                from PySide6.QtGui import QTransform
                transform = QTransform().rotate(90)
                img = img.transformed(transform)

            target = QRect(sprite.packed_x, sprite.packed_y,
                          sprite.packed_width, sprite.packed_height)
            painter.drawImage(target, img)

        painter.end()
        return atlas

    @staticmethod
    def save_image(image: QImage, path: str, fmt: str = "PNG", quality: int = -1):
        """Save the atlas image to disk."""
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        image.save(path, fmt, quality)

    @staticmethod
    def export_data(sprites: list[SpriteData], atlas_width: int, atlas_height: int,
                    settings: AtlasSettings, image_filename: str,
                    output_path: str, fmt: str = "JSON (Hash)"):
        """Export the atlas data file."""
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

        if fmt.startswith("JSON"):
            data = Exporter._build_json(sprites, atlas_width, atlas_height,
                                         image_filename, fmt == "JSON (Array)", settings)
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)

        elif fmt.startswith("XML"):
            xml_str = Exporter._build_xml(sprites, atlas_width, atlas_height,
                                           image_filename, fmt, settings)
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(xml_str)

        elif fmt == "CSS":
            css = Exporter._build_css(sprites, image_filename)
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(css)

        elif fmt == "Plain Text":
            text = Exporter._build_text(sprites, atlas_width, atlas_height, image_filename)
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(text)

    @staticmethod
    def _build_json(sprites, aw, ah, image_file, as_array, settings):
        meta = {
            "app": "HeituTexturePacker",
            "version": "1.0",
            "image": image_file,
            "format": settings.image_format,
            "size": {"w": aw, "h": ah},
            "scale": str(settings.scale),
        }

        frames_data = {}
        frames_list = []

        for s in sprites:
            frame_info = {
                "frame": {"x": s.packed_x, "y": s.packed_y, "w": s.packed_width, "h": s.packed_height},
                "rotated": s.rotated,
                "trimmed": s.trimmed is not None,
                "spriteSourceSize": {
                    "x": s.trimmed.x if s.trimmed else 0,
                    "y": s.trimmed.y if s.trimmed else 0,
                    "w": s.effective_width,
                    "h": s.effective_height,
                },
                "sourceSize": {"w": s.original_width, "h": s.original_height},
            }
            if as_array:
                frame_info["filename"] = s.filename
                frames_list.append(frame_info)
            else:
                frames_data[s.filename] = frame_info

        return {"frames": frames_list if as_array else frames_data, "meta": meta}

    @staticmethod
    def _build_xml(sprites, aw, ah, image_file, xml_format, settings):
        if xml_format == "XML (Cocos2d)":
            return Exporter._build_cocos2d_xml(sprites, aw, ah, image_file, settings)

        root = ET.Element("TextureAtlas")
        root.set("imagePath", image_file)
        root.set("width", str(aw))
        root.set("height", str(ah))

        for s in sprites:
            sub = ET.SubElement(root, "SubTexture" if xml_format == "XML (Unity)" else "sprite")
            sub.set("name", s.name)
            sub.set("x", str(s.packed_x))
            sub.set("y", str(s.packed_y))
            sub.set("width", str(s.packed_width))
            sub.set("height", str(s.packed_height))
            if s.rotated:
                sub.set("rotated", "true")
            if s.trimmed:
                sub.set("frameX", str(-s.trimmed.x))
                sub.set("frameY", str(-s.trimmed.y))
                sub.set("frameWidth", str(s.original_width))
                sub.set("frameHeight", str(s.original_height))

        rough = ET.tostring(root, encoding="unicode")
        return minidom.parseString(rough).toprettyxml(indent="  ")

    @staticmethod
    def _build_cocos2d_xml(sprites, aw, ah, image_file, settings):
        root = ET.Element("plist")
        root.set("version", "1.0")
        d = ET.SubElement(root, "dict")

        ET.SubElement(d, "key").text = "frames"
        frames_dict = ET.SubElement(d, "dict")

        for s in sprites:
            ET.SubElement(frames_dict, "key").text = s.filename
            fd = ET.SubElement(frames_dict, "dict")

            def add_kv(key, val):
                ET.SubElement(fd, "key").text = key
                ET.SubElement(fd, "string").text = val

            add_kv("frame", "{{%d,%d},{%d,%d}}" % (s.packed_x, s.packed_y, s.packed_width, s.packed_height))
            add_kv("offset", "{0,0}")
            ET.SubElement(fd, "key").text = "rotated"
            ET.SubElement(fd, "true" if s.rotated else "false")
            add_kv("sourceSize", "{%d,%d}" % (s.original_width, s.original_height))

        ET.SubElement(d, "key").text = "metadata"
        md = ET.SubElement(d, "dict")
        ET.SubElement(md, "key").text = "textureFileName"
        ET.SubElement(md, "string").text = image_file
        ET.SubElement(md, "key").text = "size"
        ET.SubElement(md, "string").text = "{%d,%d}" % (aw, ah)

        rough = ET.tostring(root, encoding="unicode")
        return minidom.parseString(rough).toprettyxml(indent="  ")

    @staticmethod
    def _build_css(sprites, image_file):
        lines = ["/* Generated by HeituTexturePacker */\n"]
        for s in sprites:
            cls = s.name.replace(" ", "-").replace(".", "-")
            lines.append(f".{cls} {{")
            lines.append(f"  background-image: url('{image_file}');")
            lines.append(f"  background-position: -{s.packed_x}px -{s.packed_y}px;")
            lines.append(f"  width: {s.packed_width}px;")
            lines.append(f"  height: {s.packed_height}px;")
            lines.append("}\n")
        return "\n".join(lines)

    @staticmethod
    def _build_text(sprites, aw, ah, image_file):
        lines = [
            f"# HeituTexturePacker Output",
            f"image: {image_file}",
            f"size: {aw} x {ah}",
            f"sprites: {len(sprites)}",
            "",
        ]
        for s in sprites:
            lines.append(f"{s.filename}: x={s.packed_x} y={s.packed_y} w={s.packed_width} h={s.packed_height}"
                        f"{' rotated' if s.rotated else ''}")
        return "\n".join(lines)
