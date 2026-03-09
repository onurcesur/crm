"""
Styles module for the Personal CRM application.
Contains dark theme styling for PyQt6 widgets.
"""

# Dark theme stylesheet
DARK_THEME = """
/* Global Settings */
QWidget {
    background-color: #1a1a2e;
    color: #eaeaea;
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 12px;
}

/* Main Window */
QMainWindow {
    background-color: #1a1a2e;
}

/* Sidebar */
QFrame#sidebar {
    background-color: #16213e;
    border-right: 1px solid #0f3460;
    min-width: 180px;
    max-width: 220px;
}

/* Navigation Buttons */
QPushButton#navButton {
    background-color: transparent;
    border: none;
    border-radius: 8px;
    padding: 12px 16px;
    text-align: left;
    font-size: 13px;
    color: #b8b8b8;
}

QPushButton#navButton:hover {
    background-color: #0f3460;
    color: #eaeaea;
}

QPushButton#navButton:checked {
    background-color: #e94560;
    color: white;
}

/* Content Area */
QFrame#contentArea {
    background-color: #1a1a2e;
    border: none;
}

/* Labels */
QLabel {
    background-color: transparent;
    color: #eaeaea;
    font-size: 12px;
}

QLabel#headerLabel {
    font-size: 24px;
    font-weight: bold;
    color: #e94560;
    padding: 10px;
}

QLabel#subHeaderLabel {
    font-size: 16px;
    font-weight: bold;
    color: #0f3460;
    padding: 5px;
}

/* Line Edit (Text Input) */
QLineEdit {
    background-color: #16213e;
    border: 1px solid #0f3460;
    border-radius: 6px;
    padding: 8px 12px;
    color: #eaeaea;
    selection-background-color: #e94560;
}

QLineEdit:focus {
    border: 2px solid #e94560;
}

QLineEdit:disabled {
    background-color: #0d0d1a;
    color: #666666;
}

/* Text Edit */
QTextEdit {
    background-color: #16213e;
    border: 1px solid #0f3460;
    border-radius: 6px;
    padding: 8px;
    color: #eaeaea;
}

QTextEdit:focus {
    border: 2px solid #e94560;
}

/* Combo Box */
QComboBox {
    background-color: #16213e;
    border: 1px solid #0f3460;
    border-radius: 6px;
    padding: 8px 12px;
    color: #eaeaea;
    min-width: 100px;
}

QComboBox:hover {
    border: 1px solid #e94560;
}

QComboBox::drop-down {
    border: none;
    width: 30px;
}

QComboBox::down-arrow {
    image: none;
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 8px solid #e94560;
    margin-right: 10px;
}

QComboBox QAbstractItemView {
    background-color: #16213e;
    border: 1px solid #0f3460;
    selection-background-color: #e94560;
    color: #eaeaea;
}

/* Push Button */
QPushButton {
    background-color: #0f3460;
    border: none;
    border-radius: 6px;
    padding: 10px 20px;
    color: #eaeaea;
    font-weight: bold;
    min-width: 80px;
}

QPushButton:hover {
    background-color: #e94560;
}

QPushButton:pressed {
    background-color: #c73e54;
}

QPushButton:disabled {
    background-color: #2a2a4a;
    color: #666666;
}

/* Primary Button */
QPushButton#primaryButton {
    background-color: #e94560;
    color: white;
}

QPushButton#primaryButton:hover {
    background-color: #ff6b8a;
}

/* Danger Button */
QPushButton#dangerButton {
    background-color: #dc3545;
}

QPushButton#dangerButton:hover {
    background-color: #ff4757;
}

/* Table */
QTableWidget {
    background-color: #16213e;
    border: 1px solid #0f3460;
    border-radius: 8px;
    gridline-color: #0f3460;
    selection-background-color: #e94560;
    selection-color: white;
    alternate-background-color: #1a1a2e;
}

QTableWidget::item {
    padding: 8px;
    border-bottom: 1px solid #0f3460;
    color: #eaeaea;
}

QTableWidget::item:selected {
    background-color: #e94560;
    color: white;
}

QTableWidget::item:hover {
    background-color: #0f3460;
    color: #eaeaea;
}

QHeaderView::section {
    background-color: #0f3460;
    color: #eaeaea;
    padding: 10px;
    border: none;
    border-bottom: 2px solid #e94560;
    font-weight: bold;
}

QHeaderView::section:hover {
    background-color: #16213e;
}

/* Scroll Bar */
QScrollBar:vertical {
    background-color: #16213e;
    width: 12px;
    border-radius: 6px;
}

QScrollBar::handle:vertical {
    background-color: #0f3460;
    border-radius: 6px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background-color: #e94560;
}

QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical {
    height: 0px;
}

QScrollBar:horizontal {
    background-color: #16213e;
    height: 12px;
    border-radius: 6px;
}

QScrollBar::handle:horizontal {
    background-color: #0f3460;
    border-radius: 6px;
    min-width: 30px;
}

QScrollBar::handle:horizontal:hover {
    background-color: #e94560;
}

QScrollBar::add-line:horizontal,
QScrollBar::sub-line:horizontal {
    width: 0px;
}

/* Group Box */
QGroupBox {
    background-color: #16213e;
    border: 1px solid #0f3460;
    border-radius: 8px;
    margin-top: 12px;
    padding-top: 10px;
}

QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 0 10px;
    color: #e94560;
    font-weight: bold;
}

/* Spin Box */
QSpinBox {
    background-color: #16213e;
    border: 1px solid #0f3460;
    border-radius: 6px;
    padding: 8px 12px;
    color: #eaeaea;
}

QSpinBox:focus {
    border: 2px solid #e94560;
}

/* Date Edit */
QDateEdit {
    background-color: #16213e;
    border: 1px solid #0f3460;
    border-radius: 6px;
    padding: 8px 12px;
    color: #eaeaea;
}

QDateEdit:focus {
    border: 2px solid #e94560;
}

/* CheckBox */
QCheckBox {
    color: #eaeaea;
    spacing: 8px;
}

QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border-radius: 4px;
    border: 1px solid #0f3460;
    background-color: #16213e;
}

QCheckBox::indicator:checked {
    background-color: #e94560;
    border-color: #e94560;
}

QCheckBox::indicator:hover {
    border-color: #e94560;
}

/* Tab Widget */
QTabWidget::pane {
    border: 1px solid #0f3460;
    border-radius: 8px;
    background-color: #16213e;
}

QTabBar::tab {
    background-color: #0f3460;
    color: #eaeaea;
    padding: 10px 20px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    margin-right: 2px;
}

QTabBar::tab:selected {
    background-color: #e94560;
    color: white;
}

QTabBar::tab:hover {
    background-color: #16213e;
}

/* Menu */
QMenu {
    background-color: #16213e;
    border: 1px solid #0f3460;
    border-radius: 6px;
    padding: 5px;
}

QMenu::item {
    padding: 8px 25px;
    border-radius: 4px;
}

QMenu::item:selected {
    background-color: #e94560;
}

QMenu::separator {
    height: 1px;
    background-color: #0f3460;
    margin: 5px 10px;
}

/* Message Box */
QMessageBox {
    background-color: #16213e;
}

QMessageBox QLabel {
    color: #eaeaea;
}

/* Splitter */
QSplitter::handle {
    background-color: #0f3460;
}

QSplitter::handle:hover {
    background-color: #e94560;
}

/* Progress Bar */
QProgressBar {
    background-color: #16213e;
    border: none;
    border-radius: 6px;
    text-align: center;
    color: #eaeaea;
}

QProgressBar::chunk {
    background-color: #e94560;
    border-radius: 6px;
}

/* Tool Tip */
QToolTip {
    background-color: #16213e;
    border: 1px solid #e94560;
    color: #eaeaea;
    padding: 5px;
    border-radius: 4px;
}

/* List Widget */
QListWidget {
    background-color: #16213e;
    border: 1px solid #0f3460;
    border-radius: 8px;
}

QListWidget::item {
    padding: 8px;
    border-radius: 4px;
}

QListWidget::item:selected {
    background-color: #e94560;
    color: white;
}

QListWidget::item:hover {
    background-color: #0f3460;
}
"""

# Color palette for reference
COLORS = {
    'background': '#1a1a2e',
    'sidebar': '#16213e',
    'primary': '#e94560',
    'secondary': '#0f3460',
    'text': '#eaeaea',
    'text_dim': '#b8b8b8',
    'danger': '#dc3545',
    'success': '#28a745',
    'warning': '#ffc107',
    'info': '#17a2b8',
}
