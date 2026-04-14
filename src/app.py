"""
Main application window for HeituTexturePacker.
"""

import json
import os
import sys
from pathlib import Path

from PySide6.QtCore import Qt, QTimer, QSettings, QSize
from PySide6.QtGui import QAction, QIcon, QKeySequence, QImage
from PySide6.QtWidgets import (QMainWindow, QApplication, QSplitter, QWidget,
                                QVBoxLayout, QHBoxLayout, QMessageBox,
                                QFileDialog, QStatusBar, QToolBar, QLabel,
                                QProgressDialog)

from .models import SpriteData, AtlasSettings, ProjectData
from .packer import pack_sprites, PackHeuristic
from .exporter import Exporter
from .preview import PreviewPanel
from .sprite_list import SpriteListWidget
from .settings import SettingsPanel
from .theme import DARK_THEME, COLORS


class MainWindow(QMainWindow):
    """Main application window."""

    APP_NAME = "HeituTexturePacker"
    APP_VERSION = "1.0.0"

    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"{self.APP_NAME} v{self.APP_VERSION}")
        self.setMinimumSize(900, 550)
        self.resize(1440, 900)

        self._atlas_image = None
        self._pack_result = None
        self._auto_pack_timer = QTimer()
        self._auto_pack_timer.setSingleShot(True)
        self._auto_pack_timer.setInterval(300)
        self._auto_pack_timer.timeout.connect(self._do_pack)

        self._project_path = None

        self._setup_ui()
        self._setup_menus()
        self._setup_toolbar()
        self._setup_statusbar()
        self._connect_signals()
        self._restore_state()

    def _setup_ui(self):
        # Central widget with splitter
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        splitter = QSplitter(Qt.Orientation.Horizontal)

        # Left: Sprite list
        self.sprite_list = SpriteListWidget()
        self.sprite_list.setMinimumWidth(220)
        self.sprite_list.setMaximumWidth(500)
        splitter.addWidget(self.sprite_list)

        # Center: Preview
        self.preview_panel = PreviewPanel()
        splitter.addWidget(self.preview_panel)

        # Right: Settings
        self.settings_panel = SettingsPanel()
        self.settings_panel.setMinimumWidth(240)
        self.settings_panel.setMaximumWidth(450)
        splitter.addWidget(self.settings_panel)

        splitter.setSizes([300, 700, 320])
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)
        splitter.setStretchFactor(2, 0)

        main_layout.addWidget(splitter)

    def _setup_menus(self):
        menubar = self.menuBar()

        # File
        file_menu = menubar.addMenu("&File")

        new_action = QAction("New Project", self)
        new_action.setShortcut(QKeySequence.StandardKey.New)
        new_action.triggered.connect(self._new_project)
        file_menu.addAction(new_action)

        open_action = QAction("Open Project...", self)
        open_action.setShortcut(QKeySequence.StandardKey.Open)
        open_action.triggered.connect(self._open_project)
        file_menu.addAction(open_action)

        save_action = QAction("Save Project", self)
        save_action.setShortcut(QKeySequence.StandardKey.Save)
        save_action.triggered.connect(self._save_project)
        file_menu.addAction(save_action)

        save_as_action = QAction("Save Project As...", self)
        save_as_action.setShortcut(QKeySequence("Ctrl+Shift+S"))
        save_as_action.triggered.connect(self._save_project_as)
        file_menu.addAction(save_as_action)

        file_menu.addSeparator()

        add_sprites_action = QAction("Add Sprites...", self)
        add_sprites_action.setShortcut(QKeySequence("Ctrl+I"))
        add_sprites_action.triggered.connect(self.sprite_list.add_sprites_dialog)
        file_menu.addAction(add_sprites_action)

        add_folder_action = QAction("Add Folder...", self)
        add_folder_action.setShortcut(QKeySequence("Ctrl+Shift+I"))
        add_folder_action.triggered.connect(self.sprite_list.add_folder_dialog)
        file_menu.addAction(add_folder_action)

        file_menu.addSeparator()

        export_action = QAction("Export Atlas...", self)
        export_action.setShortcut(QKeySequence("Ctrl+E"))
        export_action.triggered.connect(self._export_atlas)
        file_menu.addAction(export_action)

        file_menu.addSeparator()

        quit_action = QAction("Quit", self)
        quit_action.setShortcut(QKeySequence.StandardKey.Quit)
        quit_action.triggered.connect(self.close)
        file_menu.addAction(quit_action)

        # Edit
        edit_menu = menubar.addMenu("&Edit")

        remove_action = QAction("Remove Selected", self)
        remove_action.setShortcut(QKeySequence.StandardKey.Delete)
        remove_action.triggered.connect(self.sprite_list.remove_selected)
        edit_menu.addAction(remove_action)

        clear_action = QAction("Clear All", self)
        clear_action.triggered.connect(self.sprite_list.clear_all)
        edit_menu.addAction(clear_action)

        edit_menu.addSeparator()

        pack_action = QAction("Pack Now", self)
        pack_action.setShortcut(QKeySequence("Ctrl+P"))
        pack_action.triggered.connect(self._do_pack)
        edit_menu.addAction(pack_action)

        # View
        view_menu = menubar.addMenu("&View")

        fit_action = QAction("Fit in View", self)
        fit_action.setShortcut(QKeySequence("Ctrl+0"))
        fit_action.triggered.connect(self.preview_panel.preview.fit_view)
        view_menu.addAction(fit_action)

        zoom_in_action = QAction("Zoom In", self)
        zoom_in_action.setShortcut(QKeySequence.StandardKey.ZoomIn)
        zoom_in_action.triggered.connect(lambda: self.preview_panel.preview.set_zoom(
            self.preview_panel.preview.get_zoom() * 1.25))
        view_menu.addAction(zoom_in_action)

        zoom_out_action = QAction("Zoom Out", self)
        zoom_out_action.setShortcut(QKeySequence.StandardKey.ZoomOut)
        zoom_out_action.triggered.connect(lambda: self.preview_panel.preview.set_zoom(
            self.preview_panel.preview.get_zoom() / 1.25))
        view_menu.addAction(zoom_out_action)

        self.show_borders_action = QAction("Show Sprite Borders", self)
        self.show_borders_action.setCheckable(True)
        self.show_borders_action.setChecked(True)
        self.show_borders_action.toggled.connect(
            self.preview_panel.preview.show_sprite_borders)
        view_menu.addAction(self.show_borders_action)

        # Help
        help_menu = menubar.addMenu("&Help")

        about_action = QAction("About", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)

    def _setup_toolbar(self):
        toolbar = QToolBar("Main Toolbar")
        toolbar.setMovable(False)
        toolbar.setIconSize(QSize(20, 20))
        self.addToolBar(toolbar)

        # Add sprites
        add_btn = QAction("➕ Add Sprites", self)
        add_btn.setToolTip("Add sprite images (Ctrl+I)")
        add_btn.triggered.connect(self.sprite_list.add_sprites_dialog)
        toolbar.addAction(add_btn)

        add_folder_btn = QAction("📁 Add Folder", self)
        add_folder_btn.setToolTip("Add images from folder (Ctrl+Shift+I)")
        add_folder_btn.triggered.connect(self.sprite_list.add_folder_dialog)
        toolbar.addAction(add_folder_btn)

        toolbar.addSeparator()

        # Pack
        pack_btn = QAction("⚡ Pack", self)
        pack_btn.setToolTip("Pack sprites into atlas (Ctrl+P)")
        pack_btn.triggered.connect(self._do_pack)
        toolbar.addAction(pack_btn)

        # Export
        export_btn = QAction("💾 Export", self)
        export_btn.setToolTip("Export atlas (Ctrl+E)")
        export_btn.triggered.connect(self._export_atlas)
        toolbar.addAction(export_btn)

        toolbar.addSeparator()

        # View controls
        fit_btn = QAction("🔲 Fit View", self)
        fit_btn.setToolTip("Fit atlas in view (Ctrl+0)")
        fit_btn.triggered.connect(self.preview_panel.preview.fit_view)
        toolbar.addAction(fit_btn)

    def _setup_statusbar(self):
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready — Drag and drop images to get started")

    def _connect_signals(self):
        self.sprite_list.sprites_changed.connect(self._schedule_pack)
        self.settings_panel.settings_changed.connect(self._schedule_pack)
        self.sprite_list.sprite_selected.connect(self._on_sprite_selected)

    def _schedule_pack(self):
        """Schedule auto-pack with debounce."""
        self._auto_pack_timer.start()

    def _do_pack(self):
        """Perform the actual packing."""
        sprites = self.sprite_list.sprites
        if not sprites:
            self.preview_panel.preview.set_atlas(None)
            self.preview_panel.update_info(0, 0, 0, 0)
            self.status_bar.showMessage("No sprites to pack")
            return

        settings = self.settings_panel.get_settings()

        self.status_bar.showMessage("Packing sprites...")
        QApplication.processEvents()

        try:
            self._run_pack(sprites, settings)
        except Exception as e:
            self.status_bar.showMessage(f"Packing failed: {e}")
            import traceback
            traceback.print_exc()

    def _run_pack(self, sprites, settings):
        """Internal pack implementation."""

        # Trim if needed
        if settings.trim_sprites:
            for s in sprites:
                if s.trimmed is None:
                    s.calculate_trim()

        # Build input dict
        sprite_dict = {}
        for s in sprites:
            w = s.effective_width if settings.trim_sprites else s.original_width
            h = s.effective_height if settings.trim_sprites else s.original_height
            sprite_dict[s.path] = (w, h)

        # Pack
        heuristic = PackHeuristic[settings.heuristic] if isinstance(settings.heuristic, str) else PackHeuristic.BEST_SHORT_SIDE_FIT
        result = pack_sprites(
            sprite_dict,
            max_width=settings.max_width,
            max_height=settings.max_height,
            padding=settings.shape_padding,
            allow_rotation=settings.allow_rotation,
            heuristic=heuristic,
            pot=settings.power_of_two,
            square=settings.force_square,
        )

        self._pack_result = result

        # Update sprite packed positions
        placed_dict = {sid: rect for sid, rect in result.placed}
        for s in sprites:
            if s.path in placed_dict:
                r = placed_dict[s.path]
                s.packed_x = r.x
                s.packed_y = r.y
                s.packed_width = r.width
                s.packed_height = r.height
                s.rotated = r.rotated

        # Render atlas image
        placed_sprites = [s for s in sprites if s.path in placed_dict]
        atlas_img = Exporter.export_atlas_image(placed_sprites, result.width, result.height, settings)
        self._atlas_image = atlas_img

        # Update preview
        sprite_rects = [(s.name, s.packed_x, s.packed_y, s.packed_width, s.packed_height)
                       for s in placed_sprites]
        self.preview_panel.preview.set_atlas(atlas_img, sprite_rects)
        self.preview_panel.update_info(result.width, result.height, len(placed_sprites), result.occupancy)

        failed_count = len(result.failed)
        msg = f"Packed {len(placed_sprites)} sprites into {result.width}×{result.height} atlas ({result.occupancy:.1%} occupancy)"
        if failed_count:
            msg += f" — ⚠ {failed_count} sprites could not fit!"
        self.status_bar.showMessage(msg)

    def _on_sprite_selected(self, sprite: SpriteData):
        if sprite and self._pack_result:
            self.preview_panel.preview.highlight_sprite(
                sprite.name, sprite.packed_x, sprite.packed_y,
                sprite.packed_width, sprite.packed_height
            )
        else:
            self.preview_panel.preview.clear_highlight()

    def _export_atlas(self):
        if not self._atlas_image or not self._pack_result:
            QMessageBox.warning(self, "Export", "Nothing to export. Pack sprites first.")
            return

        settings = self.settings_panel.get_settings()
        output_dir = self.settings_panel.get_output_path()
        output_name = self.settings_panel.get_output_name()

        if not output_dir:
            output_dir = QFileDialog.getExistingDirectory(self, "Select Export Directory")
            if not output_dir:
                return
            self.settings_panel.output_path_edit.setText(output_dir)

        img_ext = settings.image_format.lower()
        if img_ext == "jpg":
            img_ext = "jpg"
        img_path = os.path.join(output_dir, f"{output_name}.{img_ext}")
        data_ext = "json" if "JSON" in settings.output_format else "xml" if "XML" in settings.output_format else "css" if settings.output_format == "CSS" else "txt"
        data_path = os.path.join(output_dir, f"{output_name}.{data_ext}")

        # Save image
        Exporter.save_image(self._atlas_image, img_path, settings.image_format)

        # Save data
        placed_sprites = []
        placed_dict = {sid: rect for sid, rect in self._pack_result.placed}
        for s in self.sprite_list.sprites:
            if s.path in placed_dict:
                placed_sprites.append(s)

        Exporter.export_data(
            placed_sprites,
            self._pack_result.width,
            self._pack_result.height,
            settings,
            f"{output_name}.{img_ext}",
            data_path,
            settings.output_format,
        )

        self.status_bar.showMessage(f"Exported to {output_dir}/{output_name}")
        QMessageBox.information(self, "Export Complete",
                              f"Atlas exported successfully!\n\n"
                              f"Image: {img_path}\n"
                              f"Data: {data_path}")

    def _new_project(self):
        self.sprite_list.clear_all()
        self._atlas_image = None
        self._pack_result = None
        self._project_path = None
        self.preview_panel.preview.set_atlas(None)
        self.preview_panel.update_info(0, 0, 0, 0)
        self.setWindowTitle(f"{self.APP_NAME} v{self.APP_VERSION}")
        self.status_bar.showMessage("New project created")

    def _save_project(self):
        if self._project_path:
            self._do_save_project(self._project_path)
        else:
            self._save_project_as()

    def _save_project_as(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "Save Project", "", "HeituTexturePacker Project (*.htpproj)")
        if path:
            self._do_save_project(path)

    def _do_save_project(self, path: str):
        settings = self.settings_panel.get_settings()
        project = {
            "version": self.APP_VERSION,
            "sprites": [{"path": s.path} for s in self.sprite_list.sprites],
            "settings": {
                "max_width": settings.max_width,
                "max_height": settings.max_height,
                "padding": settings.shape_padding,
                "allow_rotation": settings.allow_rotation,
                "trim_sprites": settings.trim_sprites,
                "power_of_two": settings.power_of_two,
                "force_square": settings.force_square,
                "border_padding": settings.border_padding,
                "shape_padding": settings.shape_padding,
                "inner_padding": settings.inner_padding,
                "extrude": settings.extrude,
                "heuristic": settings.heuristic,
                "output_format": settings.output_format,
                "image_format": settings.image_format,
                "scale": settings.scale,
            },
            "output_path": self.settings_panel.get_output_path(),
            "output_name": self.settings_panel.get_output_name(),
        }
        with open(path, "w", encoding="utf-8") as f:
            json.dump(project, f, indent=2, ensure_ascii=False)
        self._project_path = path
        self.setWindowTitle(f"{self.APP_NAME} — {Path(path).stem}")
        self.status_bar.showMessage(f"Project saved to {path}")

    def _open_project(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Open Project", "", "HeituTexturePacker Project (*.htpproj)")
        if not path:
            return

        try:
            with open(path, "r", encoding="utf-8") as f:
                project = json.load(f)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load project:\n{e}")
            return

        self._new_project()
        self._project_path = path

        # Load sprites
        sprite_paths = [s["path"] for s in project.get("sprites", []) if os.path.exists(s["path"])]
        if sprite_paths:
            self.sprite_list.add_files(sprite_paths)

        # Load settings
        s = project.get("settings", {})
        if "max_width" in s:
            self.settings_panel.max_width_combo.setCurrentText(str(s["max_width"]))
        if "max_height" in s:
            self.settings_panel.max_height_combo.setCurrentText(str(s["max_height"]))
        if "power_of_two" in s:
            self.settings_panel.pot_check.setChecked(s["power_of_two"])
        if "force_square" in s:
            self.settings_panel.square_check.setChecked(s["force_square"])
        if "allow_rotation" in s:
            self.settings_panel.rotation_check.setChecked(s["allow_rotation"])
        if "trim_sprites" in s:
            self.settings_panel.trim_check.setChecked(s["trim_sprites"])
        if "shape_padding" in s:
            self.settings_panel.shape_padding_spin.setValue(s["shape_padding"])
        if "border_padding" in s:
            self.settings_panel.border_padding_spin.setValue(s["border_padding"])
        if "inner_padding" in s:
            self.settings_panel.inner_padding_spin.setValue(s["inner_padding"])
        if "extrude" in s:
            self.settings_panel.extrude_spin.setValue(s["extrude"])

        if project.get("output_path"):
            self.settings_panel.output_path_edit.setText(project["output_path"])
        if project.get("output_name"):
            self.settings_panel.output_name_edit.setText(project["output_name"])

        self.setWindowTitle(f"{self.APP_NAME} — {Path(path).stem}")
        self.status_bar.showMessage(f"Project loaded: {path}")

    def _show_about(self):
        QMessageBox.about(
            self, f"About {self.APP_NAME}",
            f"<h2>{self.APP_NAME}</h2>"
            f"<p>Version {self.APP_VERSION}</p>"
            f"<p>A professional texture atlas packing tool.</p>"
            f"<p>Built with PySide6 (Qt6) and MaxRects algorithm.</p>"
            f"<hr>"
            f"<p style='color: {COLORS['text_secondary']};'>© 2024 HeituBobo</p>"
        )

    def _save_state(self):
        s = QSettings(self.APP_NAME, self.APP_NAME)
        s.setValue("geometry", self.saveGeometry())
        s.setValue("windowState", self.saveState())

    def _restore_state(self):
        s = QSettings(self.APP_NAME, self.APP_NAME)
        geo = s.value("geometry")
        if geo:
            self.restoreGeometry(geo)
        state = s.value("windowState")
        if state:
            self.restoreState(state)

    def closeEvent(self, event):
        self._save_state()
        super().closeEvent(event)
