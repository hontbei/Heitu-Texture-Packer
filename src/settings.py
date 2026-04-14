"""
Settings panel for atlas configuration.
"""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QFormLayout,
                                QGroupBox, QComboBox, QSpinBox, QCheckBox,
                                QLabel, QDoubleSpinBox, QLineEdit, QPushButton,
                                QFileDialog, QScrollArea)

from .models import AtlasSettings
from .packer import PackHeuristic
from .exporter import Exporter
from .theme import COLORS


class SettingsPanel(QWidget):
    """Right panel with atlas generation settings."""

    settings_changed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.settings = AtlasSettings()
        self._setup_ui()
        self._connect_signals()

    def _setup_ui(self):
        # Use scroll area for settings
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet("QScrollArea { border: none; }")

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(10)

        # Title
        title = QLabel("Settings")
        title.setObjectName("sectionTitle")
        layout.addWidget(title)

        # ─── Texture Settings ───
        texture_group = QGroupBox("Texture")
        texture_layout = QFormLayout(texture_group)
        texture_layout.setSpacing(8)

        self.max_width_combo = QComboBox()
        self.max_height_combo = QComboBox()
        for preset in AtlasSettings.SIZE_PRESETS:
            self.max_width_combo.addItem(str(preset), preset)
            self.max_height_combo.addItem(str(preset), preset)
        self.max_width_combo.setCurrentText(str(self.settings.max_width))
        self.max_height_combo.setCurrentText(str(self.settings.max_height))

        texture_layout.addRow("Max Width:", self.max_width_combo)
        texture_layout.addRow("Max Height:", self.max_height_combo)

        self.pot_check = QCheckBox("Power of Two")
        self.pot_check.setChecked(self.settings.power_of_two)
        texture_layout.addRow(self.pot_check)

        self.square_check = QCheckBox("Force Square")
        self.square_check.setChecked(self.settings.force_square)
        texture_layout.addRow(self.square_check)

        layout.addWidget(texture_group)

        # ─── Layout Settings ───
        layout_group = QGroupBox("Layout")
        layout_form = QFormLayout(layout_group)
        layout_form.setSpacing(8)

        self.algorithm_combo = QComboBox()
        self.algorithm_combo.addItems(["MaxRects"])
        layout_form.addRow("Algorithm:", self.algorithm_combo)

        self.heuristic_combo = QComboBox()
        for h in PackHeuristic:
            self.heuristic_combo.addItem(h.value, h.name)
        layout_form.addRow("Heuristic:", self.heuristic_combo)

        self.rotation_check = QCheckBox("Allow Rotation")
        self.rotation_check.setChecked(self.settings.allow_rotation)
        layout_form.addRow(self.rotation_check)

        self.trim_check = QCheckBox("Trim Sprites")
        self.trim_check.setChecked(self.settings.trim_sprites)
        layout_form.addRow(self.trim_check)

        layout.addWidget(layout_group)

        # ─── Spacing Settings ───
        spacing_group = QGroupBox("Spacing")
        spacing_form = QFormLayout(spacing_group)
        spacing_form.setSpacing(8)

        self.border_padding_spin = QSpinBox()
        self.border_padding_spin.setRange(0, 32)
        self.border_padding_spin.setValue(self.settings.border_padding)
        spacing_form.addRow("Border Padding:", self.border_padding_spin)

        self.shape_padding_spin = QSpinBox()
        self.shape_padding_spin.setRange(0, 32)
        self.shape_padding_spin.setValue(self.settings.shape_padding)
        spacing_form.addRow("Shape Padding:", self.shape_padding_spin)

        self.inner_padding_spin = QSpinBox()
        self.inner_padding_spin.setRange(0, 32)
        self.inner_padding_spin.setValue(self.settings.inner_padding)
        spacing_form.addRow("Inner Padding:", self.inner_padding_spin)

        self.extrude_spin = QSpinBox()
        self.extrude_spin.setRange(0, 8)
        self.extrude_spin.setValue(self.settings.extrude)
        spacing_form.addRow("Extrude:", self.extrude_spin)

        layout.addWidget(spacing_group)

        # ─── Output Settings ───
        output_group = QGroupBox("Output")
        output_form = QFormLayout(output_group)
        output_form.setSpacing(8)

        self.format_combo = QComboBox()
        self.format_combo.addItems(Exporter.FORMATS)
        output_form.addRow("Data Format:", self.format_combo)

        self.image_format_combo = QComboBox()
        self.image_format_combo.addItems(Exporter.IMAGE_FORMATS)
        output_form.addRow("Image Format:", self.image_format_combo)

        self.scale_spin = QDoubleSpinBox()
        self.scale_spin.setRange(0.1, 4.0)
        self.scale_spin.setSingleStep(0.1)
        self.scale_spin.setValue(self.settings.scale)
        self.scale_spin.setDecimals(1)
        output_form.addRow("Scale:", self.scale_spin)

        self.premultiply_check = QCheckBox("Premultiply Alpha")
        self.premultiply_check.setChecked(self.settings.premultiply_alpha)
        output_form.addRow(self.premultiply_check)

        layout.addWidget(output_group)

        # ─── File Output ───
        file_group = QGroupBox("File")
        file_form = QFormLayout(file_group)
        file_form.setSpacing(8)

        self.output_name_edit = QLineEdit("atlas")
        file_form.addRow("Name:", self.output_name_edit)

        path_row = QHBoxLayout()
        self.output_path_edit = QLineEdit()
        self.output_path_edit.setPlaceholderText("Select output directory...")
        self.output_path_edit.setReadOnly(True)
        browse_btn = QPushButton("Browse...")
        browse_btn.clicked.connect(self._browse_output)
        path_row.addWidget(self.output_path_edit, 1)
        path_row.addWidget(browse_btn)
        file_form.addRow("Path:", path_row)

        layout.addWidget(file_group)

        layout.addStretch()

        scroll.setWidget(content)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)

    def _connect_signals(self):
        self.max_width_combo.currentIndexChanged.connect(self._emit_changed)
        self.max_height_combo.currentIndexChanged.connect(self._emit_changed)
        self.pot_check.toggled.connect(self._emit_changed)
        self.square_check.toggled.connect(self._emit_changed)
        self.heuristic_combo.currentIndexChanged.connect(self._emit_changed)
        self.rotation_check.toggled.connect(self._emit_changed)
        self.trim_check.toggled.connect(self._emit_changed)
        self.border_padding_spin.valueChanged.connect(self._emit_changed)
        self.shape_padding_spin.valueChanged.connect(self._emit_changed)
        self.inner_padding_spin.valueChanged.connect(self._emit_changed)
        self.extrude_spin.valueChanged.connect(self._emit_changed)
        self.format_combo.currentIndexChanged.connect(self._emit_changed)
        self.image_format_combo.currentIndexChanged.connect(self._emit_changed)
        self.scale_spin.valueChanged.connect(self._emit_changed)
        self.premultiply_check.toggled.connect(self._emit_changed)

    def _emit_changed(self):
        self.settings_changed.emit()

    def _browse_output(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Output Directory")
        if folder:
            self.output_path_edit.setText(folder)

    def get_settings(self) -> AtlasSettings:
        """Read current UI values into an AtlasSettings object."""
        s = AtlasSettings()
        s.max_width = self.max_width_combo.currentData()
        s.max_height = self.max_height_combo.currentData()
        s.power_of_two = self.pot_check.isChecked()
        s.force_square = self.square_check.isChecked()
        s.algorithm = self.algorithm_combo.currentText()
        s.heuristic = self.heuristic_combo.currentData()
        s.allow_rotation = self.rotation_check.isChecked()
        s.trim_sprites = self.trim_check.isChecked()
        s.border_padding = self.border_padding_spin.value()
        s.shape_padding = self.shape_padding_spin.value()
        s.inner_padding = self.inner_padding_spin.value()
        s.extrude = self.extrude_spin.value()
        s.output_format = self.format_combo.currentText()
        s.image_format = self.image_format_combo.currentText()
        s.scale = self.scale_spin.value()
        s.premultiply_alpha = self.premultiply_check.isChecked()
        return s

    def get_output_path(self) -> str:
        return self.output_path_edit.text()

    def get_output_name(self) -> str:
        return self.output_name_edit.text() or "atlas"
