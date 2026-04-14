"""
Sprite list widget with thumbnails and drag-drop support.
"""

from pathlib import Path

from PySide6.QtCore import Qt, Signal, QMimeData, QUrl, QSize
from PySide6.QtGui import QIcon, QPixmap, QDragEnterEvent, QDropEvent, QColor, QPainter, QAction
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QListWidget,
                                QListWidgetItem, QLabel, QPushButton, QFileDialog,
                                QAbstractItemView, QMenu, QLineEdit)

from .models import SpriteData
from .theme import COLORS

IMAGE_FILTERS = "Images (*.png *.jpg *.jpeg *.bmp *.gif *.webp *.tga *.tiff);;All Files (*)"


class SpriteListWidget(QWidget):
    """Left panel showing list of imported sprites."""

    sprites_changed = Signal()
    sprite_selected = Signal(object)  # SpriteData or None

    def __init__(self, parent=None):
        super().__init__(parent)
        self.sprites: list[SpriteData] = []
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)

        # Header
        title = QLabel("Sprites")
        title.setObjectName("sectionTitle")
        layout.addWidget(title)

        # Search
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 Search sprites...")
        self.search_input.setClearButtonEnabled(True)
        self.search_input.textChanged.connect(self._filter_sprites)
        layout.addWidget(self.search_input)

        # Buttons
        btn_row = QHBoxLayout()
        btn_row.setSpacing(6)

        self.add_btn = QPushButton("+ Add")
        self.add_btn.setObjectName("primaryButton")
        self.add_btn.setToolTip("Add sprite images")
        self.add_btn.clicked.connect(self.add_sprites_dialog)

        self.add_folder_btn = QPushButton("📁 Folder")
        self.add_folder_btn.setToolTip("Add all images from a folder")
        self.add_folder_btn.clicked.connect(self.add_folder_dialog)

        self.remove_btn = QPushButton("✕ Remove")
        self.remove_btn.setToolTip("Remove selected sprites")
        self.remove_btn.clicked.connect(self.remove_selected)

        self.clear_btn = QPushButton("🗑 Clear")
        self.clear_btn.setToolTip("Remove all sprites")
        self.clear_btn.clicked.connect(self.clear_all)

        btn_row.addWidget(self.add_btn)
        btn_row.addWidget(self.add_folder_btn)
        btn_row.addWidget(self.remove_btn)
        btn_row.addWidget(self.clear_btn)
        layout.addLayout(btn_row)

        # List
        self.list_widget = QListWidget()
        self.list_widget.setIconSize(QSize(48, 48))
        self.list_widget.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.list_widget.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.list_widget.customContextMenuRequested.connect(self._context_menu)
        self.list_widget.currentItemChanged.connect(self._on_selection_changed)
        self.list_widget.setDragDropMode(QAbstractItemView.DragDropMode.InternalMove)

        # Enable drag & drop from file explorer
        self.setAcceptDrops(True)

        layout.addWidget(self.list_widget, 1)

        # Info
        self.info_label = QLabel("0 sprites")
        self.info_label.setObjectName("dimLabel")
        layout.addWidget(self.info_label)

    def add_sprites_dialog(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, "Add Sprites", "", IMAGE_FILTERS
        )
        if files:
            self.add_files(files)

    def add_folder_dialog(self):
        folder = QFileDialog.getExistingDirectory(self, "Add Folder")
        if folder:
            path = Path(folder)
            exts = {'.png', '.jpg', '.jpeg', '.bmp', '.gif', '.webp', '.tga', '.tiff'}
            files = [str(f) for f in path.iterdir() if f.suffix.lower() in exts]
            if files:
                self.add_files(sorted(files))

    def add_files(self, file_paths: list[str]):
        existing = {s.path for s in self.sprites}
        added = 0
        for fp in file_paths:
            if fp in existing:
                continue
            sprite = SpriteData(id=fp, path=fp)
            sprite.load_image()
            if sprite.original_width == 0:
                continue  # Skip files that failed to load
            self.sprites.append(sprite)
            self._add_list_item(sprite)
            added += 1
        self._update_info()
        if added > 0:
            self.sprites_changed.emit()

    def _add_list_item(self, sprite: SpriteData):
        item = QListWidgetItem()
        item.setText(f"{sprite.filename}\n{sprite.original_width} × {sprite.original_height}")
        item.setData(Qt.ItemDataRole.UserRole, sprite.path)

        thumb = sprite.get_thumbnail(48)
        if thumb and not thumb.isNull():
            item.setIcon(QIcon(thumb))

        self.list_widget.addItem(item)

    def remove_selected(self):
        selected = self.list_widget.selectedItems()
        if not selected:
            return
        paths_to_remove = {item.data(Qt.ItemDataRole.UserRole) for item in selected}
        self.sprites = [s for s in self.sprites if s.path not in paths_to_remove]
        for item in selected:
            self.list_widget.takeItem(self.list_widget.row(item))
        self._update_info()
        self.sprites_changed.emit()

    def clear_all(self):
        self.sprites.clear()
        self.list_widget.clear()
        self._update_info()
        self.sprites_changed.emit()

    def _filter_sprites(self, text: str):
        text = text.lower()
        for i in range(self.list_widget.count()):
            item = self.list_widget.item(i)
            item.setHidden(text not in item.text().lower())

    def _on_selection_changed(self, current, previous):
        if current:
            path = current.data(Qt.ItemDataRole.UserRole)
            sprite = next((s for s in self.sprites if s.path == path), None)
            self.sprite_selected.emit(sprite)
        else:
            self.sprite_selected.emit(None)

    def _context_menu(self, pos):
        menu = QMenu(self)
        remove_action = QAction("Remove Selected", self)
        remove_action.triggered.connect(self.remove_selected)
        menu.addAction(remove_action)

        clear_action = QAction("Clear All", self)
        clear_action.triggered.connect(self.clear_all)
        menu.addAction(clear_action)

        menu.exec(self.list_widget.mapToGlobal(pos))

    def _update_info(self):
        count = len(self.sprites)
        total_pixels = sum(s.original_width * s.original_height for s in self.sprites)
        if total_pixels > 1_000_000:
            size_str = f"{total_pixels / 1_000_000:.1f}M pixels"
        else:
            size_str = f"{total_pixels:,} pixels"
        self.info_label.setText(f"{count} sprite{'s' if count != 1 else ''} | {size_str}")

    # Drag & Drop support
    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dragMoveEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event: QDropEvent):
        exts = {'.png', '.jpg', '.jpeg', '.bmp', '.gif', '.webp', '.tga', '.tiff'}
        files = []
        for url in event.mimeData().urls():
            path = url.toLocalFile()
            if Path(path).is_file() and Path(path).suffix.lower() in exts:
                files.append(path)
            elif Path(path).is_dir():
                files.extend(str(f) for f in Path(path).iterdir()
                           if f.suffix.lower() in exts)
        if files:
            self.add_files(sorted(files))
            event.acceptProposedAction()
