"""
Personal CRM Application Package.

A PyQt6-based personal CRM with SQLite backend.
"""

from .database import Database, get_database

# Import GUI components only when needed (requires PyQt6 and display)
def _import_gui_components():
    """Lazily import GUI components."""
    from .main_window import MainWindow
    from .contacts_page import ContactsPage, ContactForm, ContactsTable
    from .pages import (
        InteractionsPage, 
        RemindersPage, 
        DashboardPage, 
        RelationshipMapPage
    )
    from .styles import DARK_THEME, COLORS
    return MainWindow, ContactsPage, ContactForm, ContactsTable, DARK_THEME, COLORS

__version__ = "1.0.0"
__all__ = [
    "Database",
    "get_database",
    "MainWindow",
    "ContactsPage",
    "ContactForm",
    "ContactsTable",
    "InteractionsPage",
    "RemindersPage",
    "DashboardPage",
    "RelationshipMapPage",
    "DARK_THEME",
    "COLORS",
]


def __getattr__(name):
    """Lazy import for GUI components."""
    if name in ("MainWindow", "ContactsPage", "ContactForm", "ContactsTable", 
                "DARK_THEME", "COLORS"):
        components = _import_gui_components()
        return {
            "MainWindow": components[0],
            "ContactsPage": components[1],
            "ContactForm": components[2],
            "ContactsTable": components[3],
            "DARK_THEME": components[4],
            "COLORS": components[5],
        }[name]
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
