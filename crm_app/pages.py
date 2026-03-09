"""
Pages module for the Personal CRM application.
Contains placeholder pages, the Interactions page, and the Reminders page.
"""

from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView,
    QTextEdit, QComboBox, QMessageBox, QFrame, QDateEdit,
    QGroupBox, QSplitter, QAbstractItemView, QCheckBox, QTabWidget
)
from PyQt6.QtCore import Qt, pyqtSignal, QDate
from PyQt6.QtGui import QColor, QBrush

from .database import Database


# Interaction types
INTERACTION_TYPES = [
    "Meeting",
    "Email",
    "Phone Call",
    "Coffee",
    "Lunch",
    "Video Call",
    "Conference",
    "Other"
]


class InteractionForm(QWidget):
    """Widget for adding/editing interactions."""
    
    interaction_added = pyqtSignal()
    interaction_updated = pyqtSignal()
    form_cleared = pyqtSignal()
    
    def __init__(self, db: Database, parent=None):
        super().__init__(parent)
        self.db = db
        self.current_interaction_id: Optional[int] = None
        self.current_contact_id: Optional[int] = None
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the form UI."""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        # Form title
        self.title_label = QLabel("Add New Interaction")
        self.title_label.setObjectName("headerLabel")
        layout.addWidget(self.title_label)
        
        # Contact selection
        contact_layout = QHBoxLayout()
        contact_label = QLabel("Contact:")
        self.contact_combo = QComboBox()
        self.contact_combo.setMinimumWidth(200)
        contact_layout.addWidget(contact_label)
        contact_layout.addWidget(self.contact_combo, stretch=1)
        layout.addLayout(contact_layout)
        
        # Date and Type row
        row1 = QHBoxLayout()
        date_label = QLabel("Date:")
        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDate(QDate.currentDate())
        self.date_input.setDisplayFormat("yyyy-MM-dd")
        
        type_label = QLabel("Type:")
        self.type_combo = QComboBox()
        self.type_combo.addItems(INTERACTION_TYPES)
        
        row1.addWidget(date_label)
        row1.addWidget(self.date_input)
        row1.addWidget(type_label)
        row1.addWidget(self.type_combo)
        layout.addLayout(row1)
        
        # Notes
        notes_label = QLabel("Notes:")
        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText("Interaction notes...")
        self.notes_input.setMaximumHeight(120)
        layout.addWidget(notes_label)
        layout.addWidget(self.notes_input)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        
        self.save_button = QPushButton("Save")
        self.save_button.setObjectName("primaryButton")
        self.save_button.clicked.connect(self.save_interaction)
        
        self.clear_button = QPushButton("Clear")
        self.clear_button.clicked.connect(self.clear_form)
        
        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.clicked.connect(self.cancel_edit)
        self.cancel_button.setVisible(False)
        
        button_layout.addWidget(self.save_button)
        button_layout.addWidget(self.clear_button)
        button_layout.addWidget(self.cancel_button)
        button_layout.addStretch()
        
        layout.addLayout(button_layout)
        layout.addStretch()
    
    def load_contacts(self):
        """Load contacts into the combo box."""
        self.contact_combo.clear()
        contacts = self.db.get_all_contacts()
        for contact in contacts:
            name = f"{contact.get('name', '')} {contact.get('surname', '') or ''}".strip()
            self.contact_combo.addItem(name, contact['id'])
    
    def set_contact(self, contact_id: int):
        """Set the selected contact."""
        self.current_contact_id = contact_id
        for i in range(self.contact_combo.count()):
            if self.contact_combo.itemData(i) == contact_id:
                self.contact_combo.setCurrentIndex(i)
                break
    
    def save_interaction(self):
        """Save or update an interaction."""
        contact_id = self.contact_combo.currentData()
        if not contact_id:
            QMessageBox.warning(self, "Validation Error", "Please select a contact!")
            return
        
        # FIX: Correctly get date from widget and append current time for TIMESTAMP
        interaction_date = self.date_input.date().toString("yyyy-MM-dd") + " " + datetime.now().strftime("%H:%M:%S")
        interaction_type = self.type_combo.currentText()
        notes = self.notes_input.toPlainText().strip() or None
        
        if self.current_interaction_id:
            # Update existing interaction
            success = self.db.update_interaction(
                self.current_interaction_id,
                interaction_type=interaction_type,
                description=notes
            )
            if success:
                QMessageBox.information(self, "Success", "Interaction updated successfully!")
                self.interaction_updated.emit()
                self.clear_form()
            else:
                QMessageBox.warning(self, "Error", "Failed to update interaction.")
        else:
            # Add new interaction
            cursor = self.db.connection.cursor()
            cursor.execute('''
                INSERT INTO interactions (contact_id, interaction_type, description, interaction_date)
                VALUES (?, ?, ?, ?)
            ''', (contact_id, interaction_type, notes, interaction_date))
            self.db.connection.commit()
            interaction_id = cursor.lastrowid
            
            if interaction_id:
                QMessageBox.information(self, "Success", "Interaction added successfully!")
                self.interaction_added.emit()
                self.clear_form()
            else:
                QMessageBox.warning(self, "Error", "Failed to add interaction.")
    
    def clear_form(self):
        """Clear all form fields."""
        self.date_input.setDate(QDate.currentDate())
        self.type_combo.setCurrentIndex(0)
        self.notes_input.clear()
        self.current_interaction_id = None
        self.title_label.setText("Add New Interaction")
        self.cancel_button.setVisible(False)
        self.form_cleared.emit()
    
    def load_interaction(self, interaction_id: int):
        """Load an interaction for editing."""
        interaction = self.db.get_interaction(interaction_id)
        if interaction:
            self.current_interaction_id = interaction_id
            # Set contact
            self.set_contact(interaction.get('contact_id'))
            # Set date
            date_str = interaction.get('interaction_date', '')
            if date_str:
                date = QDate.fromString(date_str[:10], "yyyy-MM-dd")
                self.date_input.setDate(date)
            # Set type
            type_str = interaction.get('interaction_type', '')
            index = self.type_combo.findText(type_str)
            if index >= 0:
                self.type_combo.setCurrentIndex(index)
            # Set notes
            self.notes_input.setPlainText(interaction.get('description', '') or '')
            self.title_label.setText("Edit Interaction")
            self.cancel_button.setVisible(True)
    
    def cancel_edit(self):
        """Cancel editing and clear the form."""
        self.clear_form()


class InteractionsTable(QWidget):
    """Widget for displaying interactions in a table."""
    
    interaction_selected = pyqtSignal(int)
    interaction_deleted = pyqtSignal()
    contact_view_details = pyqtSignal(int)  # Signal to view contact details
    
    def __init__(self, db: Database, parent=None):
        super().__init__(parent)
        self.db = db
        self.interactions: List[Dict[str, Any]] = []
        self.setup_ui()
        self.load_interactions()
    
    def setup_ui(self):
        """Setup the table UI."""
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        
        # Search and filter bar
        search_layout = QHBoxLayout()
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search interactions...")
        self.search_input.textChanged.connect(self.filter_interactions)
        
        self.type_filter = QComboBox()
        self.type_filter.addItem("All Types", None)
        self.type_filter.addItems(INTERACTION_TYPES)
        self.type_filter.currentIndexChanged.connect(self.filter_by_type)
        
        self.contact_filter = QComboBox()
        self.contact_filter.addItem("All Contacts", None)
        self.contact_filter.currentIndexChanged.connect(self.filter_by_contact)
        
        self.refresh_button = QPushButton("Refresh")
        self.refresh_button.clicked.connect(self.on_refresh_click)
        
        search_layout.addWidget(self.search_input, stretch=2)
        search_layout.addWidget(self.type_filter, stretch=1)
        search_layout.addWidget(self.contact_filter, stretch=1)
        search_layout.addWidget(self.refresh_button)
        
        layout.addLayout(search_layout)
        
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "Contact", "Date", "Type", "Days Ago", "Notes", "Actions", "View"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.doubleClicked.connect(self.on_double_click)
        
        layout.addWidget(self.table)
    
    def on_refresh_click(self):
        """Handle refresh button click."""
        self.load_interactions()
    
    def on_double_click(self, index):
        """Handle double click on table row."""
        if index.row() < len(self.interactions):
            interaction = self.interactions[index.row()]
            contact_id = interaction.get('contact_id')
            if contact_id:
                self.contact_view_details.emit(contact_id)
    
    def load_interactions(self, interactions: List[Dict[str, Any]] = None):
        """Load interactions into the table."""
        if interactions is None:
            self.interactions = self.db.get_all_interactions()
        else:
            self.interactions = interactions
        
        # Ensure self.interactions is always a list
        if not isinstance(self.interactions, list):
            self.interactions = []
        
        self.update_contact_filter()
        self.refresh_table()
    
    def update_contact_filter(self):
        """Update the contact filter dropdown."""
        current = self.contact_filter.currentData()
        self.contact_filter.blockSignals(True)
        self.contact_filter.clear()
        self.contact_filter.addItem("All Contacts", None)
        
        contacts = set()
        for interaction in self.interactions:
            contact_name = interaction.get('contact_name', '')
            contact_id = interaction.get('contact_id')
            if contact_name and contact_id:
                contacts.add((contact_id, contact_name))
        
        for contact_id, contact_name in sorted(contacts, key=lambda x: x[1]):
            self.contact_filter.addItem(contact_name, contact_id)
        
        # Restore selection
        for i in range(self.contact_filter.count()):
            if self.contact_filter.itemData(i) == current:
                self.contact_filter.setCurrentIndex(i)
                break
        
        self.contact_filter.blockSignals(False)
    
    def calculate_days_ago(self, date_str: str) -> int:
        """Calculate days ago from a date string."""
        try:
            # Parse the date string
            if ' ' in date_str:
                date_str = date_str.split(' ')[0]
            interaction_date = datetime.strptime(date_str, "%Y-%m-%d")
            today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
            delta = today - interaction_date
            return delta.days
        except:
            return -1
    
    def refresh_table(self):
        """Refresh the table with current interactions."""
        self.table.clearContents()
        self.table.setRowCount(len(self.interactions))
        
        for row, interaction in enumerate(self.interactions):
            # Contact name
            contact_name = interaction.get('contact_name', '') or interaction.get('name', '')
            contact_item = QTableWidgetItem(contact_name)
            contact_item.setData(Qt.ItemDataRole.UserRole, interaction['id'])
            self.table.setItem(row, 0, contact_item)
            
            # Date
            date_str = interaction.get('interaction_date', '')
            if date_str:
                display_date = date_str[:10] if len(date_str) >= 10 else date_str
            else:
                display_date = ''
            self.table.setItem(row, 1, QTableWidgetItem(display_date))
            
            # Type
            self.table.setItem(row, 2, QTableWidgetItem(interaction.get('interaction_type', '') or ''))
            
            # Days ago
            days_ago = self.calculate_days_ago(date_str)
            if days_ago == 0:
                days_text = "Today"
            elif days_ago == 1:
                days_text = "Yesterday"
            elif days_ago > 1:
                days_text = f"{days_ago} days ago"
            else:
                days_text = "Unknown"
            
            days_item = QTableWidgetItem(days_text)
            
            # Highlight if more than 30 days
            if days_ago > 30:
                days_item.setBackground(QBrush(QColor("#dc3545")))
                days_item.setForeground(QBrush(QColor("white")))
            
            self.table.setItem(row, 3, days_item)
            
            # Notes
            notes = interaction.get('description', '') or ''
            if len(notes) > 50:
                notes = notes[:47] + "..."
            self.table.setItem(row, 4, QTableWidgetItem(notes))
            
            # Actions - use properties instead of lambdas
            actions_widget = QWidget()
            actions_layout = QHBoxLayout(actions_widget)
            actions_layout.setContentsMargins(4, 4, 4, 4)
            actions_layout.setSpacing(4)
            
            edit_btn = QPushButton("Edit")
            edit_btn.setProperty("interactionId", interaction['id'])
            edit_btn.clicked.connect(self._on_edit_interaction)
            
            delete_btn = QPushButton("Delete")
            delete_btn.setObjectName("dangerButton")
            delete_btn.setProperty("interactionId", interaction['id'])
            delete_btn.clicked.connect(self._on_delete_interaction)
            
            actions_layout.addWidget(edit_btn)
            actions_layout.addWidget(delete_btn)
            
            self.table.setCellWidget(row, 5, actions_widget)
            
            # View contact button
            view_btn = QPushButton("View Contact")
            view_btn.setProperty("contactId", interaction.get('contact_id'))
            view_btn.clicked.connect(self._on_view_contact)
            self.table.setCellWidget(row, 6, view_btn)
    
    def _on_edit_interaction(self):
        sender = self.sender()
        if sender:
            iid = sender.property("interactionId")
            if iid:
                self.edit_interaction(iid)
    
    def _on_delete_interaction(self):
        sender = self.sender()
        if sender:
            iid = sender.property("interactionId")
            if iid:
                self.delete_interaction(iid)
    
    def _on_view_contact(self):
        sender = self.sender()
        if sender:
            cid = sender.property("contactId")
            if cid:
                self.view_contact(cid)
    
    def view_contact(self, contact_id: int):
        """Emit signal to view contact details."""
        if contact_id:
            self.contact_view_details.emit(contact_id)
    
    def filter_interactions(self, search_term: str):
        """Filter interactions by search term."""
        if search_term:
            filtered = self.db.search_interactions(search_term)
        else:
            filtered = self.db.get_all_interactions()
        self.load_interactions(filtered)
    
    def filter_by_type(self, index: int):
        self.apply_filters()
    
    def filter_by_contact(self, index: int):
        self.apply_filters()
    
    def apply_filters(self):
        interaction_type = self.type_filter.currentText() if self.type_filter.currentIndex() > 0 else None
        contact_id = self.contact_filter.currentData()
        search_term = self.search_input.text().strip()
        
        filtered = self.db.get_all_interactions()
        if contact_id:
            filtered = [i for i in filtered if i.get('contact_id') == contact_id]
        if interaction_type:
            filtered = [i for i in filtered if i.get('interaction_type') == interaction_type]
        if search_term:
            search_lower = search_term.lower()
            filtered = [i for i in filtered if 
                       search_lower in (i.get('description', '') or '').lower() or
                       search_lower in (i.get('contact_name', '') or '').lower() or
                       search_lower in (i.get('interaction_type', '') or '').lower()]
        
        self.interactions = filtered if isinstance(filtered, list) else []
        self.refresh_table()
    
    def edit_interaction(self, interaction_id: int):
        self.interaction_selected.emit(interaction_id)
    
    def delete_interaction(self, interaction_id: int):
        reply = QMessageBox.question(
            self, "Confirm Delete", "Are you sure you want to delete this interaction?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            if self.db.delete_interaction(interaction_id):
                QMessageBox.information(self, "Success", "Interaction deleted")
                self.load_interactions()


class InteractionsPage(QWidget):
    """Main interactions page combining form and table."""
    contact_view_details = pyqtSignal(int)  # Signal to view contact details in main window
    
    def __init__(self, db: Database, parent=None):
        super().__init__(parent)
        self.db = db
        self.setup_ui()
    
    def setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)
        
        form_container = QFrame()
        form_container.setMaximumWidth(400)
        form_layout = QVBoxLayout(form_container)
        self.interaction_form = InteractionForm(self.db)
        form_layout.addWidget(self.interaction_form)
        
        table_container = QFrame()
        table_layout = QVBoxLayout(table_container)
        header = QLabel("Interactions")
        header.setObjectName("headerLabel")
        table_layout.addWidget(header)
        self.interactions_table = InteractionsTable(self.db)
        table_layout.addWidget(self.interactions_table)
        
        self.interaction_form.interaction_added.connect(self.interactions_table.load_interactions)
        self.interaction_form.interaction_updated.connect(self.interactions_table.load_interactions)
        self.interactions_table.interaction_selected.connect(self.interaction_form.load_interaction)
        self.interactions_table.interaction_deleted.connect(self.interaction_form.clear_form)
        self.interactions_table.contact_view_details.connect(self.contact_view_details.emit)
        
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.addWidget(form_container)
        splitter.addWidget(table_container)
        splitter.setSizes([350, 650])
        layout.addWidget(splitter)
    
    def refresh(self):
        self.interaction_form.load_contacts()
        self.interactions_table.load_interactions()


class ReminderForm(QWidget):
    """Widget for adding reminders."""
    reminder_added = pyqtSignal()
    
    def __init__(self, db: Database, parent=None):
        super().__init__(parent)
        self.db = db
        self.setup_ui()
        
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        
        title_label = QLabel("Add New Reminder")
        title_label.setObjectName("headerLabel")
        layout.addWidget(title_label)
        
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("Reminder Title *")
        layout.addWidget(self.title_input)
        
        contact_layout = QHBoxLayout()
        contact_layout.addWidget(QLabel("Contact:"))
        self.contact_combo = QComboBox()
        contact_layout.addWidget(self.contact_combo, stretch=1)
        layout.addLayout(contact_layout)
        
        self.one_time_radio = QCheckBox("One-time")
        self.one_time_radio.setChecked(True)
        self.recurring_radio = QCheckBox("Recurring")
        
        type_layout = QHBoxLayout()
        type_layout.addWidget(self.one_time_radio)
        type_layout.addWidget(self.recurring_radio)
        layout.addLayout(type_layout)
        
        self.date_group = QGroupBox("Date")
        date_layout = QVBoxLayout(self.date_group)
        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDate(QDate.currentDate())
        date_layout.addWidget(self.date_input)
        layout.addWidget(self.date_group)
        
        self.recurring_group = QGroupBox("Recurrence")
        rec_layout = QVBoxLayout(self.recurring_group)
        self.period_combo = QComboBox()
        self.period_combo.addItems(["daily", "weekly", "monthly"])
        rec_layout.addWidget(self.period_combo)
        self.recurring_group.setVisible(False)
        layout.addWidget(self.recurring_group)
        
        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText("Notes...")
        self.notes_input.setMaximumHeight(80)
        layout.addWidget(QLabel("Notes:"))
        layout.addWidget(self.notes_input)
        
        self.one_time_radio.toggled.connect(self.on_one_time_toggled)
        self.recurring_radio.toggled.connect(self.on_recurring_toggled)
        
        save_btn = QPushButton("Add Reminder")
        save_btn.setObjectName("primaryButton")
        save_btn.clicked.connect(self.save_reminder)
        layout.addWidget(save_btn)
        layout.addStretch()
        
    def on_one_time_toggled(self, checked):
        if checked:
            self.recurring_radio.setChecked(False)
            self.date_group.setVisible(True)
            self.recurring_group.setVisible(False)
            
    def on_recurring_toggled(self, checked):
        if checked:
            self.one_time_radio.setChecked(False)
            self.date_group.setVisible(False)
            self.recurring_group.setVisible(True)
            
    def load_contacts(self):
        self.contact_combo.clear()
        self.contact_combo.addItem("None", None)
        for c in self.db.get_all_contacts():
            self.contact_combo.addItem(f"{c['name']} {c['surname'] or ''}".strip(), c['id'])
            
    def save_reminder(self):
        title = self.title_input.text().strip()
        if not title:
            QMessageBox.warning(self, "Error", "Title is required")
            return
            
        contact_id = self.contact_combo.currentData()
        notes = self.notes_input.toPlainText().strip()
        is_recurring = self.recurring_radio.isChecked()
        period = self.period_combo.currentText() if is_recurring else None
        
        reminder_date = self.date_input.date().toString("yyyy-MM-dd") + " 09:00:00"
        
        self.db.add_reminder(title, reminder_date, contact_id, notes, is_recurring, period)
        QMessageBox.information(self, "Success", "Reminder added")
        self.title_input.clear()
        self.notes_input.clear()
        self.reminder_added.emit()


class RemindersPage(QWidget):
    """Main reminders page."""
    def __init__(self, db: Database, parent=None):
        super().__init__(parent)
        self.db = db
        self.setup_ui()
        
    def setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        self.form = ReminderForm(self.db)
        layout.addWidget(self.form, stretch=1)
        
        self.tabs = QTabWidget()
        self.pending_table = self.create_table()
        self.past_table = self.create_table()
        self.completed_table = self.create_table()
        
        self.tabs.addTab(self.pending_table, "Pending")
        self.tabs.addTab(self.past_table, "Past")
        self.tabs.addTab(self.completed_table, "Completed")
        layout.addWidget(self.tabs, stretch=3)
        
        self.form.reminder_added.connect(self.refresh)
        
    def create_table(self):
        table = QTableWidget()
        table.setColumnCount(5)
        table.setHorizontalHeaderLabels(["Title", "Contact", "Date", "Recurring", "Actions"])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table.setAlternatingRowColors(True)
        table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        return table
        
    def refresh(self):
        self.form.load_contacts()
        self.load_table_data(self.pending_table, 'pending')
        self.load_table_data(self.past_table, 'past')
        self.load_table_data(self.completed_table, 'completed')
        
    def load_table_data(self, table, status):
        data = self.db.get_reminders_by_status(status)
        table.clearContents()
        table.setRowCount(len(data))
        for i, r in enumerate(data):
            table.setItem(i, 0, QTableWidgetItem(r['title']))
            table.setItem(i, 1, QTableWidgetItem(r['contact_name'] or "None"))
            table.setItem(i, 2, QTableWidgetItem(r['reminder_date'][:16]))
            table.setItem(i, 3, QTableWidgetItem(f"Yes ({r['recurrence_period']})" if r['is_recurring'] else "No"))
            
            if status != 'completed':
                done_btn = QPushButton("Complete")
                done_btn.setProperty("reminderId", r['id'])
                done_btn.clicked.connect(self._on_complete_reminder)
                table.setCellWidget(i, 4, done_btn)
            else:
                table.setItem(i, 4, QTableWidgetItem("Completed"))
    
    def _on_complete_reminder(self):
        sender = self.sender()
        if sender:
            rid = sender.property("reminderId")
            if rid:
                self.mark_done(rid)
                
    def mark_done(self, rid):
        self.db.complete_reminder(rid)
        self.refresh()


class PlaceholderPage(QWidget):
    def __init__(self, title: str, description: str = "", parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label = QLabel(title)
        title_label.setObjectName("headerLabel")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        desc_label = QLabel(description)
        desc_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)
        layout.addWidget(desc_label)
    
    def refresh(self):
        pass


class DashboardPage(QWidget):
    """Dashboard page with statistics and visualizations."""
    
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # Title
        title = QLabel("Dashboard")
        title.setObjectName("headerLabel")
        layout.addWidget(title)
        
        # Summary cards row
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(15)
        
        self.total_contacts_card = self.create_stat_card("Total Contacts", "0", "#e94560")
        self.new_contacts_card = self.create_stat_card("New This Month", "0", "#0f3460")
        self.interactions_card = self.create_stat_card("Interactions This Month", "0", "#16213e")
        self.overdue_card = self.create_stat_card("Overdue Reminders", "0", "#dc3545")
        
        cards_layout.addWidget(self.total_contacts_card)
        cards_layout.addWidget(self.new_contacts_card)
        cards_layout.addWidget(self.interactions_card)
        cards_layout.addWidget(self.overdue_card)
        layout.addLayout(cards_layout)
        
        # Content row
        content_layout = QHBoxLayout()
        content_layout.setSpacing(20)
        
        # Left column - Lists
        left_column = QVBoxLayout()
        
        # Most interacted contacts
        most_interacted_group = QGroupBox("Most Interacted Contacts")
        most_interacted_layout = QVBoxLayout(most_interacted_group)
        self.most_interacted_list = QTableWidget()
        self.most_interacted_list.setColumnCount(2)
        self.most_interacted_list.setHorizontalHeaderLabels(["Contact", "Interactions"])
        self.most_interacted_list.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.most_interacted_list.setMaximumHeight(180)
        self.most_interacted_list.setAlternatingRowColors(True)
        most_interacted_layout.addWidget(self.most_interacted_list)
        left_column.addWidget(most_interacted_group)
        
        # Inactive contacts
        inactive_group = QGroupBox("Inactive Contacts (>30 days)")
        inactive_layout = QVBoxLayout(inactive_group)
        self.inactive_list = QTableWidget()
        self.inactive_list.setColumnCount(2)
        self.inactive_list.setHorizontalHeaderLabels(["Contact", "Last Interaction"])
        self.inactive_list.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.inactive_list.setMaximumHeight(180)
        self.inactive_list.setAlternatingRowColors(True)
        inactive_layout.addWidget(self.inactive_list)
        left_column.addWidget(inactive_group)
        
        left_widget = QWidget()
        left_widget.setLayout(left_column)
        content_layout.addWidget(left_widget, stretch=1)
        
        # Right column - Charts
        right_column = QVBoxLayout()
        
        # Interactions by type (bar chart simulation)
        interactions_chart_group = QGroupBox("Interactions by Type")
        interactions_chart_layout = QVBoxLayout(interactions_chart_group)
        self.interactions_chart_widget = QWidget()
        self.interactions_chart_layout = QVBoxLayout(self.interactions_chart_widget)
        interactions_chart_layout.addWidget(self.interactions_chart_widget)
        right_column.addWidget(interactions_chart_group)
        
        # Tag distribution (pie chart simulation)
        tags_chart_group = QGroupBox("Tag Distribution")
        tags_chart_layout = QVBoxLayout(tags_chart_group)
        self.tags_chart_widget = QWidget()
        self.tags_chart_layout = QVBoxLayout(self.tags_chart_widget)
        tags_chart_layout.addWidget(self.tags_chart_widget)
        right_column.addWidget(tags_chart_group)
        
        right_widget = QWidget()
        right_widget.setLayout(right_column)
        content_layout.addWidget(right_widget, stretch=1)
        
        layout.addLayout(content_layout)
    
    def create_stat_card(self, title: str, value: str, color: str) -> QFrame:
        """Create a statistics card widget."""
        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background-color: {color};
                border-radius: 10px;
                padding: 15px;
            }}
            QLabel {{
                color: white;
            }}
        """)
        
        layout = QVBoxLayout(card)
        
        title_label = QLabel(title)
        title_label.setStyleSheet("font-size: 12px; font-weight: bold;")
        
        value_label = QLabel(value)
        value_label.setObjectName("statValue")
        value_label.setStyleSheet("font-size: 28px; font-weight: bold;")
        
        layout.addWidget(title_label)
        layout.addWidget(value_label)
        
        # Store reference to value label for updating
        card.value_label = value_label
        
        return card
    
    def refresh(self):
        """Refresh dashboard data."""
        # Update summary cards
        total = self.db.get_total_contacts()
        self.total_contacts_card.value_label.setText(str(total))
        
        new_this_month = self.db.get_contacts_added_this_month()
        self.new_contacts_card.value_label.setText(str(new_this_month))
        
        interactions_this_month = self.db.get_interactions_this_month()
        self.interactions_card.value_label.setText(str(interactions_this_month))
        
        overdue = self.db.get_overdue_reminders_count()
        self.overdue_card.value_label.setText(str(overdue))
        
        # Update most interacted contacts
        most_interacted = self.db.get_most_interacted_contacts(5)
        self.most_interacted_list.setRowCount(len(most_interacted))
        for i, c in enumerate(most_interacted):
            name = f"{c['name']} {c['surname'] or ''}"
            self.most_interacted_list.setItem(i, 0, QTableWidgetItem(name))
            self.most_interacted_list.setItem(i, 1, QTableWidgetItem(str(c['interaction_count'])))
        
        # Update inactive contacts
        inactive = self.db.get_inactive_contacts(30)
        self.inactive_list.setRowCount(len(inactive))
        for i, c in enumerate(inactive):
            name = f"{c['name']} {c['surname'] or ''}"
            self.inactive_list.setItem(i, 0, QTableWidgetItem(name))
            last = c.get('last_interaction', 'Never')
            if last:
                last = last[:10] if len(last) >= 10 else last
            self.inactive_list.setItem(i, 1, QTableWidgetItem(last or 'Never'))
        
        # Update interactions by type chart
        self.update_interactions_chart()
        
        # Update tag distribution chart
        self.update_tags_chart()
    
    def update_interactions_chart(self):
        """Update the interactions by type bar chart."""
        # Clear existing widgets
        while self.interactions_chart_layout.count():
            item = self.interactions_chart_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        interactions = self.db.get_interactions_by_type()
        if not interactions:
            no_data = QLabel("No interaction data")
            no_data.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.interactions_chart_layout.addWidget(no_data)
            return
        
        max_count = max(i['count'] for i in interactions) if interactions else 1
        
        for interaction in interactions[:6]:  # Show top 6
            bar_widget = QWidget()
            bar_layout = QHBoxLayout(bar_widget)
            bar_layout.setContentsMargins(5, 2, 5, 2)
            
            # Type label
            type_label = QLabel(interaction['interaction_type'])
            type_label.setFixedWidth(100)
            bar_layout.addWidget(type_label)
            
            # Bar
            bar_container = QWidget()
            bar_container.setFixedHeight(20)
            bar_container.setStyleSheet("background-color: #1a1a2e; border-radius: 3px;")
            bar_container_layout = QHBoxLayout(bar_container)
            bar_container_layout.setContentsMargins(0, 0, 0, 0)
            
            bar_fill = QWidget()
            width_percent = int((interaction['count'] / max_count) * 100) if max_count > 0 else 0
            bar_fill.setFixedWidth(int(width_percent * 2))  # Scale to max 200px
            bar_fill.setStyleSheet(f"background-color: #e94560; border-radius: 3px;")
            bar_container_layout.addWidget(bar_fill)
            bar_container_layout.addStretch()
            
            bar_layout.addWidget(bar_container, stretch=1)
            
            # Count label
            count_label = QLabel(str(interaction['count']))
            count_label.setFixedWidth(40)
            bar_layout.addWidget(count_label)
            
            self.interactions_chart_layout.addWidget(bar_widget)
    
    def update_tags_chart(self):
        """Update the tag distribution visualization."""
        # Clear existing widgets
        while self.tags_chart_layout.count():
            item = self.tags_chart_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        tags = self.db.get_tag_distribution()
        if not tags:
            no_data = QLabel("No tags created")
            no_data.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.tags_chart_layout.addWidget(no_data)
            return
        
        # Create a visual representation
        for tag in tags[:8]:  # Show top 8
            tag_widget = QWidget()
            tag_layout = QHBoxLayout(tag_widget)
            tag_layout.setContentsMargins(5, 2, 5, 2)
            
            # Color indicator
            color_indicator = QLabel()
            color_indicator.setFixedSize(16, 16)
            color_indicator.setStyleSheet(f"""
                background-color: {tag.get('color', '#808080')};
                border-radius: 8px;
            """)
            tag_layout.addWidget(color_indicator)
            
            # Tag name
            name_label = QLabel(tag['name'])
            name_label.setFixedWidth(100)
            tag_layout.addWidget(name_label)
            
            # Contact count bar
            max_count = max(t['contact_count'] for t in tags) if tags else 1
            bar_container = QWidget()
            bar_container.setFixedHeight(16)
            bar_container.setStyleSheet("background-color: #1a1a2e; border-radius: 3px;")
            bar_container_layout = QHBoxLayout(bar_container)
            bar_container_layout.setContentsMargins(0, 0, 0, 0)
            
            bar_fill = QWidget()
            width_percent = int((tag['contact_count'] / max_count) * 100) if max_count > 0 else 0
            bar_fill.setFixedWidth(int(width_percent * 1.5))
            bar_fill.setStyleSheet(f"background-color: {tag.get('color', '#808080')}; border-radius: 3px;")
            bar_container_layout.addWidget(bar_fill)
            bar_container_layout.addStretch()
            
            tag_layout.addWidget(bar_container, stretch=1)
            
            # Count label
            count_label = QLabel(str(tag['contact_count']))
            count_label.setFixedWidth(30)
            tag_layout.addWidget(count_label)
            
            self.tags_chart_layout.addWidget(tag_widget)


class RelationshipMapPage(PlaceholderPage):
    def __init__(self, db, parent=None):
        super().__init__("Relationship Map", "Visualize contact relationships\n(Coming soon)")
        self.db = db

