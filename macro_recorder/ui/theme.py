from PySide6.QtGui import QColor, QPalette

ACCENT = "#E8541F"

STYLE = """
* { font-family: "Segoe UI", "Inter", sans-serif; font-size: 13px; color: #E6E6E6; }
QMainWindow, QDialog, QMessageBox { background: #151618; }
#sidebar { background: #101113; border-right: 1px solid #2A2C30; }
#bottombar { background: #101113; border-top: 1px solid #2A2C30; }
#title { font-size: 11px; font-weight: 700; color: #8C9096; letter-spacing: 1px; }
#muted { color: #8C9096; }
QLineEdit, QComboBox {
  background: #1D1F22; border: 1px solid #2F3237; border-radius: 4px; padding: 5px 8px;
  selection-background-color: #E8541F; }
QLineEdit:focus, QComboBox:focus { border-color: #E8541F; }
#name { font-size: 18px; font-weight: 600; }
QPushButton { background: #222428; border: 1px solid #33363B; border-radius: 4px; padding: 6px 12px; }
QPushButton:hover { border-color: #E8541F; }
QPushButton:pressed { background: #2B2E33; }
QPushButton:disabled { color: #5B5F65; border-color: #26282C; }
QPushButton#accent { background: #E8541F; border-color: #E8541F; color: #101113; font-weight: 700; }
QPushButton#accent:disabled { background: #5A2E1D; border-color: #5A2E1D; color: #9A8078; }
QListWidget, QTableView { background: #18191C; border: 1px solid #2A2C30; border-radius: 4px; outline: 0; }
QListWidget::item { padding: 7px 8px; }
QListWidget::item:selected { background: #2A1D18; color: #FFFFFF; border-left: 3px solid #E8541F; }
QTableView { gridline-color: #232529; alternate-background-color: #1B1D20;
  selection-background-color: #3A2318; }
QHeaderView::section { background: #101113; color: #8C9096; border: 0;
  border-bottom: 1px solid #2A2C30; padding: 6px 8px; font-weight: 600; }
QCheckBox::indicator { width: 13px; height: 13px; border: 1px solid #555A61; border-radius: 3px; }
QCheckBox::indicator:checked { background: #E8541F; border-color: #E8541F; }
QScrollBar:vertical { background: transparent; width: 10px; }
QScrollBar::handle:vertical { background: #34373C; border-radius: 4px; min-height: 30px; }
QScrollBar::add-line, QScrollBar::sub-line { height: 0; width: 0; }
QScrollBar:horizontal { background: transparent; height: 10px; }
QScrollBar::handle:horizontal { background: #34373C; border-radius: 4px; min-width: 30px; }
QScrollBar::add-page, QScrollBar::sub-page { background: transparent; }
"""


def install_qt_language(app, code: str) -> None:
    """Textes standard de Qt (choix de fichier, menus contextuels) dans la langue choisie."""
    from PySide6.QtCore import QLibraryInfo, QTranslator
    old = getattr(app, "_qt_translator", None)
    if old:
        app.removeTranslator(old)
        app._qt_translator = None
    translator = QTranslator(app)
    if code != "en" and translator.load(f"qtbase_{code}", QLibraryInfo.path(QLibraryInfo.TranslationsPath)):
        app.installTranslator(translator)
        app._qt_translator = translator


def dark_palette():
    """Couleurs des widgets dessinés par Fusion (flèches des compteurs, menus)."""
    palette = QPalette()
    for role, color in ((QPalette.Window, "#151618"), (QPalette.Base, "#1D1F22"),
                        (QPalette.Button, "#2B2E33"), (QPalette.Text, "#E6E6E6"),
                        (QPalette.ButtonText, "#E6E6E6"), (QPalette.WindowText, "#E6E6E6"),
                        (QPalette.Highlight, ACCENT), (QPalette.HighlightedText, "#FFFFFF")):
        palette.setColor(role, QColor(color))
    return palette

STYLE += """
QTreeWidget { background: #18191C; border: 1px solid #2A2C30; border-radius: 4px; outline: 0; }
QTreeWidget::item { padding: 5px 4px; }
QTreeWidget::item:selected { background: #2A1D18; color: #FFFFFF; }
QToolButton { background: #222428; border: 1px solid #33363B; border-radius: 4px; padding: 6px 10px; }
QToolButton:hover { border-color: #E8541F; }
QToolButton::menu-indicator { image: none; }
QMenu { background: #1D1F22; border: 1px solid #33363B; padding: 4px; }
QMenu::item { padding: 6px 22px; }
QMenu::item:selected { background: #3A2318; }
QMenu::item:disabled { color: #5B5F65; }
QTabWidget::pane { border: 1px solid #2A2C30; }
QTabBar::tab { background: #1D1F22; padding: 7px 14px; }
QTabBar::tab:selected { border-bottom: 2px solid #E8541F; }
#minibar { background: #101113; border: 1px solid #E8541F; }
#guide { color: #8C9096; background: #18191C; border: 1px dashed #33363B; border-radius: 4px; }
QPushButton#star { font-size: 18px; padding: 3px 10px; }
"""

STYLE += """
#card { background: #1A1B1E; border: 1px solid #2A2C30; border-radius: 10px; }
#card QLabel { background: transparent; }
#cardTitle { font-size: 15px; font-weight: 700; }
#pageTitle { font-size: 22px; font-weight: 700; }
#overlay { background: rgba(0, 0, 0, 170); }
#popup { background: #1A1B1E; border: 1px solid #3A3D42; border-radius: 10px; }
#popupTitle { font-size: 16px; font-weight: 700; }
#popup QDialog { background: transparent; }
#coach { background: #1F2023; border: 2px solid #E8541F; border-radius: 10px; }
#coach QLabel { background: transparent; }
#practice { background: #1A1B1E; border: 1px dashed #5B5F65; border-radius: 10px; }
#practice QLabel { background: transparent; }
QPushButton, QToolButton { padding: 9px 14px; border-radius: 6px; }
QPushButton#star { padding: 6px 12px; }
#minibar QPushButton { padding: 5px 4px; }
QLineEdit, QComboBox { padding: 8px 10px; border-radius: 6px; }
QSpinBox, QDoubleSpinBox, QTimeEdit { min-height: 32px; }
QHeaderView::section { padding: 10px 12px; }
QTableView::item { padding: 0 10px; }
QTreeWidget::item { padding: 8px 4px; }
QListWidget::item { padding: 10px 8px; }
QCheckBox { spacing: 9px; min-height: 26px; }
QTextBrowser { background: #1A1B1E; border: 1px solid #2A2C30; border-radius: 10px; padding: 16px 22px; font-size: 14px; }
QScrollArea, QScrollArea > QWidget > QWidget { background: #151618; }
#card, QScrollArea #card { background: #1A1B1E; }
"""
