"""
Main window module for the Personal CRM application.
Contains the main application window with sidebar navigation.
"""

from typing import Dict, Optional
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QLabel,
    QPushButton, QFrame, QStackedWidget, QSpacerItem, QSizePolicy
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont

from .database import Database
from .styles import DARK_THEME
from .contacts_page import ContactsPage
from .pages import InteractionsPage, RemindersPage, DashboardPage, RelationshipMapPage


class SidebarButton(QPushButton):
    """Custom button for sidebar navigation."""
    
    def __init__(self, text: str, icon: str = None, parent=None):
        super().__init__(text, parent)
        self.setObjectName("navButton")
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumHeight(45)
        self.setText(f"  {text}")


class Sidebar(QFrame):
    """Sidebar navigation widget."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("sidebar")
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the sidebar UI."""
        layout = QVBoxLayout(self)
        layout.setSpacing(5)
        layout.setContentsMargins(10, 20, 10, 20)
        
        # App title
        title_label = QLabel("Personal CRM")
        title_label.setStyleSheet("""
            font-size: 20px;
            font-weight: bold;
            color: #e94560;
            padding: 10px;
            margin-bottom: 20px;
        """)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)
        
        # Navigation buttons
        self.contacts_btn = SidebarButton("Contacts")
        self.interactions_btn = SidebarButton("Interactions")
        self.reminders_btn = SidebarButton("Reminders")
        self.dashboard_btn = SidebarButton("Dashboard")
        self.relationship_map_btn = SidebarButton("Relationship Map")
        
        # Set contacts as default selected
        self.contacts_btn.setChecked(True)
        
        layout.addWidget(self.contacts_btn)
        layout.addWidget(self.interactions_btn)
        layout.addWidget(self.reminders_btn)
        layout.addWidget(self.dashboard_btn)
        layout.addWidget(self.relationship_map_btn)
        
        # Add stretch to push everything up
        layout.addStretch()
        
        # Version info at bottom
        version_label = QLabel("v1.0.0")
        version_label.setStyleSheet("color: #666666; font-size: 10px;")
        version_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(version_label)


class MainWindow(QMainWindow):
    """Main application window."""
    
    def __init__(self, db_path: str = "crm.db"):
        super().__init__()
        self.db = Database(db_path)
        self.pages: Dict[str, QWidget] = {}
        self.setup_ui()
        self.setup_connections()
    
    def setup_ui(self):
        """Setup the main window UI."""
        self.setWindowTitle("Personal CRM")
        self.setMinimumSize(1200, 800)
        
        # Apply dark theme
        self.setStyleSheet(DARK_THEME)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QHBoxLayout(central_widget)
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Sidebar
        self.sidebar = Sidebar()
        main_layout.addWidget(self.sidebar)
        
        # Content area
        self.content_stack = QStackedWidget()
        self.content_stack.setObjectName("contentArea")
        
        # Create pages
        self.pages['contacts'] = ContactsPage(self.db)
        self.pages['interactions'] = InteractionsPage(self.db)
        self.pages['reminders'] = RemindersPage(self.db)
        self.pages['dashboard'] = DashboardPage(self.db)
        self.pages['relationship_map'] = RelationshipMapPage(self.db)
        
        # Add pages to stack
        self.content_stack.addWidget(self.pages['contacts'])
        self.content_stack.addWidget(self.pages['interactions'])
        self.content_stack.addWidget(self.pages['reminders'])
        self.content_stack.addWidget(self.pages['dashboard'])
        self.content_stack.addWidget(self.pages['relationship_map'])
        
        main_layout.addWidget(self.content_stack, stretch=1)
    
    def setup_connections(self):
        """Setup signal connections."""
        self.sidebar.contacts_btn.clicked.connect(
            lambda: self.switch_page('contacts')
        )
        self.sidebar.interactions_btn.clicked.connect(
            lambda: self.switch_page('interactions')
        )
        self.sidebar.reminders_btn.clicked.connect(
            lambda: self.switch_page('reminders')
        )
        self.sidebar.dashboard_btn.clicked.connect(
            lambda: self.switch_page('dashboard')
        )
        self.sidebar.relationship_map_btn.clicked.connect(
            lambda: self.switch_page('relationship_map')
        )
        
        # Connect interaction page signal to show contact details
        self.pages['interactions'].contact_view_details.connect(self.show_contact_details)
    
    def show_contact_details(self, contact_id: int):
        """Switch to contacts page and show contact details."""
        self.switch_page('contacts')
        # Call the show_details method on the contacts page
        self.pages['contacts'].show_details(contact_id)
    
    def switch_page(self, page_name: str):
        """Switch to a different page."""
        if page_name in self.pages:
            self.content_stack.setCurrentWidget(self.pages[page_name])
            
            # Update button states
            for name, page in self.pages.items():
                btn = getattr(self.sidebar, f'{name}_btn', None)
                if btn:
                    btn.setChecked(name == page_name)
            
            # Refresh the page if it has a refresh method
            if hasattr(self.pages[page_name], 'refresh'):
                self.pages[page_name].refresh()
    
    def closeEvent(self, event):
        """Handle window close event."""
        self.db.close()
        super().closeEvent(event)
