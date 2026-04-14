"""
HeituTexturePacker — A professional texture atlas packing tool.
Entry point.
"""

import sys
import os

# Ensure the project root is in Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QFontDatabase

from src.app import MainWindow
from src.theme import DARK_THEME


def main():
    # High DPI: let Qt scale automatically, round to nearest integer factor
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.RoundPreferFloor
    )

    app = QApplication(sys.argv)
    app.setApplicationName("HeituTexturePacker")
    app.setOrganizationName("HeituBobo")
    app.setApplicationVersion("1.0.0")

    # Apply theme
    app.setStyleSheet(DARK_THEME)

    # Set default font — use point size (DPI-aware)
    preferred_fonts = ["Segoe UI", "Microsoft YaHei UI", "Noto Sans", "Arial"]
    font_family = "Segoe UI"
    available = QFontDatabase.families()
    for pf in preferred_fonts:
        if pf in available:
            font_family = pf
            break
    font = QFont(font_family)
    font.setPointSize(10)  # point size scales with DPI automatically
    font.setHintingPreference(QFont.HintingPreference.PreferFullHinting)
    app.setFont(font)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
