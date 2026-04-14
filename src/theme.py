"""
Modern dark theme for HeituTexturePacker using QSS (Qt Style Sheets).
"""

# Color palette
COLORS = {
    "bg_dark": "#1a1a2e",
    "bg_medium": "#16213e",
    "bg_light": "#1f2b47",
    "bg_card": "#233050",
    "bg_input": "#0f1729",
    "bg_hover": "#2a3a5c",
    "bg_pressed": "#1e2d4a",
    "accent": "#e94560",
    "accent_hover": "#ff6b81",
    "accent_pressed": "#c73a52",
    "accent_secondary": "#0f3460",
    "text": "#e8e8e8",
    "text_secondary": "#8892a8",
    "text_dim": "#5a6478",
    "border": "#2a3a5c",
    "border_light": "#3a4a6c",
    "success": "#2ecc71",
    "warning": "#f39c12",
    "error": "#e74c3c",
    "scrollbar": "#3a4a6c",
    "scrollbar_hover": "#4a5a7c",
    "selection": "#0f3460",
    "highlight": "#e94560",
}

DARK_THEME = f"""
/* ===== Global ===== */
QWidget {{
    background-color: {COLORS['bg_dark']};
    color: {COLORS['text']};
    font-family: 'Segoe UI', 'Microsoft YaHei UI', 'Noto Sans', sans-serif;
    font-size: 13px;
    selection-background-color: {COLORS['selection']};
    selection-color: {COLORS['text']};
}}

/* ===== Main Window ===== */
QMainWindow {{
    background-color: {COLORS['bg_dark']};
}}

QMainWindow::separator {{
    background-color: {COLORS['border']};
    width: 2px;
    height: 2px;
}}

/* ===== Menu Bar ===== */
QMenuBar {{
    background-color: {COLORS['bg_medium']};
    color: {COLORS['text']};
    border-bottom: 1px solid {COLORS['border']};
    padding: 2px;
    spacing: 3px;
}}

QMenuBar::item {{
    padding: 6px 12px;
    border-radius: 4px;
    background: transparent;
}}

QMenuBar::item:selected {{
    background-color: {COLORS['bg_hover']};
}}

QMenu {{
    background-color: {COLORS['bg_medium']};
    border: 1px solid {COLORS['border']};
    border-radius: 8px;
    padding: 6px;
}}

QMenu::item {{
    padding: 8px 32px 8px 16px;
    border-radius: 4px;
}}

QMenu::item:selected {{
    background-color: {COLORS['accent']};
    color: white;
}}

QMenu::separator {{
    height: 1px;
    background: {COLORS['border']};
    margin: 4px 8px;
}}

/* ===== Tool Bar ===== */
QToolBar {{
    background-color: {COLORS['bg_medium']};
    border-bottom: 1px solid {COLORS['border']};
    padding: 4px 8px;
    spacing: 6px;
}}

QToolBar::separator {{
    width: 1px;
    background: {COLORS['border']};
    margin: 4px 6px;
}}

QToolButton {{
    background-color: transparent;
    border: none;
    border-radius: 6px;
    padding: 8px 12px;
    color: {COLORS['text']};
    font-weight: 500;
}}

QToolButton:hover {{
    background-color: {COLORS['bg_hover']};
}}

QToolButton:pressed {{
    background-color: {COLORS['bg_pressed']};
}}

QToolButton:checked {{
    background-color: {COLORS['accent']};
    color: white;
}}

/* ===== Push Buttons ===== */
QPushButton {{
    background-color: {COLORS['accent_secondary']};
    border: 1px solid {COLORS['border_light']};
    border-radius: 6px;
    padding: 8px 20px;
    color: {COLORS['text']};
    font-weight: 600;
    min-height: 18px;
}}

QPushButton:hover {{
    background-color: {COLORS['bg_hover']};
    border-color: {COLORS['accent']};
}}

QPushButton:pressed {{
    background-color: {COLORS['bg_pressed']};
}}

QPushButton:disabled {{
    background-color: {COLORS['bg_light']};
    color: {COLORS['text_dim']};
    border-color: {COLORS['border']};
}}

QPushButton#primaryButton {{
    background-color: {COLORS['accent']};
    border: none;
    color: white;
}}

QPushButton#primaryButton:hover {{
    background-color: {COLORS['accent_hover']};
}}

QPushButton#primaryButton:pressed {{
    background-color: {COLORS['accent_pressed']};
}}

/* ===== Combo Box ===== */
QComboBox {{
    background-color: {COLORS['bg_input']};
    border: 1px solid {COLORS['border']};
    border-radius: 6px;
    padding: 6px 12px;
    min-height: 20px;
    color: {COLORS['text']};
}}

QComboBox:hover {{
    border-color: {COLORS['accent']};
}}

QComboBox::drop-down {{
    border: none;
    padding-right: 8px;
}}

QComboBox::down-arrow {{
    image: none;
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 6px solid {COLORS['text_secondary']};
    margin-right: 8px;
}}

QComboBox QAbstractItemView {{
    background-color: {COLORS['bg_medium']};
    border: 1px solid {COLORS['border']};
    border-radius: 6px;
    padding: 4px;
    selection-background-color: {COLORS['accent']};
    selection-color: white;
}}

/* ===== Spin Box ===== */
QSpinBox, QDoubleSpinBox {{
    background-color: {COLORS['bg_input']};
    border: 1px solid {COLORS['border']};
    border-radius: 6px;
    padding: 6px 8px;
    min-height: 20px;
    color: {COLORS['text']};
}}

QSpinBox:hover, QDoubleSpinBox:hover {{
    border-color: {COLORS['accent']};
}}

QSpinBox::up-button, QDoubleSpinBox::up-button {{
    subcontrol-origin: border;
    subcontrol-position: top right;
    border: none;
    border-left: 1px solid {COLORS['border']};
    width: 22px;
    border-top-right-radius: 6px;
}}

QSpinBox::down-button, QDoubleSpinBox::down-button {{
    subcontrol-origin: border;
    subcontrol-position: bottom right;
    border: none;
    border-left: 1px solid {COLORS['border']};
    border-top: 1px solid {COLORS['border']};
    width: 22px;
    border-bottom-right-radius: 6px;
}}

QSpinBox::up-arrow, QDoubleSpinBox::up-arrow {{
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-bottom: 5px solid {COLORS['text_secondary']};
}}

QSpinBox::down-arrow, QDoubleSpinBox::down-arrow {{
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 5px solid {COLORS['text_secondary']};
}}

/* ===== Check Box ===== */
QCheckBox {{
    spacing: 8px;
    color: {COLORS['text']};
}}

QCheckBox::indicator {{
    width: 18px;
    height: 18px;
    border: 2px solid {COLORS['border_light']};
    border-radius: 4px;
    background-color: {COLORS['bg_input']};
}}

QCheckBox::indicator:hover {{
    border-color: {COLORS['accent']};
}}

QCheckBox::indicator:checked {{
    background-color: {COLORS['accent']};
    border-color: {COLORS['accent']};
}}

/* ===== Line Edit ===== */
QLineEdit {{
    background-color: {COLORS['bg_input']};
    border: 1px solid {COLORS['border']};
    border-radius: 6px;
    padding: 6px 12px;
    min-height: 20px;
    color: {COLORS['text']};
}}

QLineEdit:hover {{
    border-color: {COLORS['accent']};
}}

QLineEdit:focus {{
    border-color: {COLORS['accent']};
    border-width: 2px;
}}

/* ===== Group Box ===== */
QGroupBox {{
    background-color: {COLORS['bg_card']};
    border: 1px solid {COLORS['border']};
    border-radius: 10px;
    margin-top: 14px;
    padding: 16px 12px 12px 12px;
    font-weight: 600;
}}

QGroupBox::title {{
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 16px;
    padding: 2px 10px;
    background-color: {COLORS['accent']};
    border-radius: 4px;
    color: white;
    font-size: 12px;
}}

/* ===== Scroll Bars ===== */
QScrollBar:vertical {{
    background: transparent;
    width: 10px;
    border-radius: 5px;
    margin: 0;
}}

QScrollBar:horizontal {{
    background: transparent;
    height: 10px;
    border-radius: 5px;
    margin: 0;
}}

QScrollBar::handle:vertical, QScrollBar::handle:horizontal {{
    background-color: {COLORS['scrollbar']};
    border-radius: 5px;
    min-height: 30px;
    min-width: 30px;
}}

QScrollBar::handle:vertical:hover, QScrollBar::handle:horizontal:hover {{
    background-color: {COLORS['scrollbar_hover']};
}}

QScrollBar::add-line, QScrollBar::sub-line,
QScrollBar::add-page, QScrollBar::sub-page {{
    background: transparent;
    height: 0px;
    width: 0px;
}}

/* ===== List Widget ===== */
QListWidget {{
    background-color: {COLORS['bg_input']};
    border: 1px solid {COLORS['border']};
    border-radius: 8px;
    padding: 4px;
    outline: none;
}}

QListWidget::item {{
    padding: 6px 8px;
    border-radius: 4px;
    margin: 1px 2px;
}}

QListWidget::item:hover {{
    background-color: {COLORS['bg_hover']};
}}

QListWidget::item:selected {{
    background-color: {COLORS['accent']};
    color: white;
}}

/* ===== Tab Widget ===== */
QTabWidget::pane {{
    border: 1px solid {COLORS['border']};
    border-radius: 8px;
    background-color: {COLORS['bg_card']};
    top: -1px;
}}

QTabBar::tab {{
    background-color: {COLORS['bg_light']};
    border: 1px solid {COLORS['border']};
    border-bottom: none;
    padding: 8px 18px;
    margin-right: 2px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    color: {COLORS['text_secondary']};
}}

QTabBar::tab:selected {{
    background-color: {COLORS['bg_card']};
    color: {COLORS['text']};
    border-bottom: 2px solid {COLORS['accent']};
}}

QTabBar::tab:hover {{
    color: {COLORS['text']};
    background-color: {COLORS['bg_hover']};
}}

/* ===== Progress Bar ===== */
QProgressBar {{
    background-color: {COLORS['bg_input']};
    border: 1px solid {COLORS['border']};
    border-radius: 6px;
    text-align: center;
    color: {COLORS['text']};
    height: 20px;
}}

QProgressBar::chunk {{
    background-color: {COLORS['accent']};
    border-radius: 6px;
}}

/* ===== Status Bar ===== */
QStatusBar {{
    background-color: {COLORS['bg_medium']};
    border-top: 1px solid {COLORS['border']};
    color: {COLORS['text_secondary']};
    font-size: 12px;
    padding: 2px 8px;
}}

/* ===== Splitter ===== */
QSplitter::handle {{
    background-color: {COLORS['border']};
}}

QSplitter::handle:horizontal {{
    width: 2px;
}}

QSplitter::handle:vertical {{
    height: 2px;
}}

/* ===== Dock Widget ===== */
QDockWidget {{
    titlebar-close-icon: none;
    titlebar-normal-icon: none;
    color: {COLORS['text']};
}}

QDockWidget::title {{
    background-color: {COLORS['bg_medium']};
    padding: 8px 12px;
    border: 1px solid {COLORS['border']};
    border-radius: 4px;
    font-weight: 600;
}}

/* ===== Label ===== */
QLabel {{
    color: {COLORS['text']};
    background: transparent;
}}

QLabel#sectionTitle {{
    font-size: 14px;
    font-weight: 700;
    color: {COLORS['accent']};
    padding: 4px 0;
}}

QLabel#dimLabel {{
    color: {COLORS['text_secondary']};
    font-size: 11px;
}}

/* ===== Tooltip ===== */
QToolTip {{
    background-color: {COLORS['bg_medium']};
    color: {COLORS['text']};
    border: 1px solid {COLORS['border_light']};
    border-radius: 6px;
    padding: 6px 10px;
    font-size: 12px;
}}

/* ===== Header View (Tree/Table) ===== */
QHeaderView::section {{
    background-color: {COLORS['bg_medium']};
    color: {COLORS['text']};
    padding: 6px 10px;
    border: none;
    border-right: 1px solid {COLORS['border']};
    border-bottom: 1px solid {COLORS['border']};
    font-weight: 600;
}}

/* ===== Slider ===== */
QSlider::groove:horizontal {{
    height: 6px;
    background: {COLORS['bg_input']};
    border-radius: 3px;
}}

QSlider::handle:horizontal {{
    background: {COLORS['accent']};
    width: 16px;
    height: 16px;
    margin: -5px 0;
    border-radius: 8px;
}}

QSlider::handle:horizontal:hover {{
    background: {COLORS['accent_hover']};
}}
"""
