"""
Contacts page module for the Personal CRM application.
Contains the contacts management interface with form, table, tags, and detail view.
"""

import re
from datetime import datetime
from typing import Optional, List, Dict, Any
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView,
    QGroupBox, QTextEdit, QComboBox, QMessageBox, QFrame,
    QSplitter, QAbstractItemView, QStackedWidget, QColorDialog,
    QScrollArea, QCheckBox, QDialog, QDialogButtonBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QRegularExpressionValidator, QBrush, QColor
from PyQt6.QtCore import QRegularExpression

from .database import Database


def validate_email(email: str) -> bool:
    """Validate email format."""
    if not email:
        return True
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_phone(phone: str) -> bool:
    """Validate phone number."""
    if not phone:
        return True
    pattern = r'^[\d\s\-\(\)\+]+$'
    return bool(re.match(pattern, phone))


class PhoneLineEdit(QLineEdit):
    """Custom line edit that validates phone input."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setPlaceholderText("Phone (numbers only)")
        regex = QRegularExpression(r'^[\d\s\-\(\)\+]*$')
        validator = QRegularExpressionValidator(regex, self)
        self.setValidator(validator)


class TagWidget(QWidget):
    """Widget to display a tag with color."""
    def __init__(self, tag: Dict[str, Any], parent=None, removable=False, on_remove=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(4, 2, 4, 2)
        layout.setSpacing(4)
        
        color = tag.get('color', '#808080')
        name = tag.get('name', 'Tag')
        
        self.tag_label = QLabel(name)
        self.tag_label.setStyleSheet(f"""
            background-color: {color};
            color: {'white' if self.is_dark_color(color) else 'black'};
            padding: 2px 8px;
            border-radius: 4px;
            font-weight: bold;
        """)
        layout.addWidget(self.tag_label)
        
        if removable and on_remove:
            remove_btn = QPushButton("×")
            remove_btn.setFixedSize(18, 18)
            remove_btn.setStyleSheet("background: transparent; border: none; font-weight: bold;")
            remove_btn.clicked.connect(lambda: on_remove(tag['id']))
            layout.addWidget(remove_btn)
    
    def is_dark_color(self, color: str) -> bool:
        """Check if a color is dark."""
        try:
            if color.startswith('#'):
                r, g, b = int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)
                luminance = (0.299 * r + 0.587 * g + 0.114 * b) / 255
                return luminance < 0.5
        except:
            pass
        return False


class TagDialog(QDialog):
    """Dialog for adding/editing tags."""
    def __init__(self, db: Database, parent=None, tag: Dict[str, Any] = None):
        super().__init__(parent)
        self.db = db
        self.tag = tag or {}
        self.setWindowTitle("Tag" + (" Editor" if tag else " Creator"))
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        form_layout = QHBoxLayout()
        form_layout.addWidget(QLabel("Name:"))
        self.name_input = QLineEdit()
        self.name_input.setText(self.tag.get('name', ''))
        form_layout.addWidget(self.name_input)
        layout.addLayout(form_layout)
        
        color_layout = QHBoxLayout()
        color_layout.addWidget(QLabel("Color:"))
        self.color_btn = QPushButton()
        self.current_color = self.tag.get('color', '#e94560')
        self.update_color_button()
        self.color_btn.clicked.connect(self.choose_color)
        color_layout.addWidget(self.color_btn)
        color_layout.addStretch()
        layout.addLayout(color_layout)
        
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.save)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
    
    def update_color_button(self):
        self.color_btn.setStyleSheet(f"background-color: {self.current_color}; border: 1px solid #555; min-width: 60px;")
    
    def choose_color(self):
        color = QColorDialog.getColor(QColor(self.current_color), self)
        if color.isValid():
            self.current_color = color.name()
            self.update_color_button()
    
    def save(self):
        name = self.name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "Error", "Tag name is required")
            return
        
        if self.tag.get('id'):
            self.db.update_tag(self.tag['id'], name=name, color=self.current_color)
        else:
            self.db.add_tag(name, self.current_color)
        self.accept()


class TagsManagerDialog(QDialog):
    """Dialog for managing all tags."""
    def __init__(self, db: Database, parent=None):
        super().__init__(parent)
        self.db = db
        self.setWindowTitle("Manage Tags")
        self.setMinimumSize(400, 300)
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        # Add new tag button
        add_btn = QPushButton("Add New Tag")
        add_btn.clicked.connect(self.add_tag)
        layout.addWidget(add_btn)
        
        # Tags table
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Name", "Color", "Actions"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.table)
        
        # Close button
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)
        
        self.load_tags()
    
    def load_tags(self):
        tags = self.db.get_all_tags()
        self.table.setRowCount(len(tags))
        for i, tag in enumerate(tags):
            self.table.setItem(i, 0, QTableWidgetItem(tag['name']))
            
            color_item = QTableWidgetItem(tag.get('color', '#808080'))
            color_item.setBackground(QBrush(QColor(tag.get('color', '#808080'))))
            self.table.setItem(i, 1, color_item)
            
            actions = QWidget()
            al = QHBoxLayout(actions)
            al.setContentsMargins(2, 2, 2, 2)
            edit_btn = QPushButton("Edit")
            edit_btn.clicked.connect(lambda checked, t=tag: self.edit_tag(t))
            delete_btn = QPushButton("Delete", objectName="dangerButton")
            delete_btn.clicked.connect(lambda checked, tid=tag['id']: self.delete_tag(tid))
            al.addWidget(edit_btn)
            al.addWidget(delete_btn)
            self.table.setCellWidget(i, 2, actions)
    
    def add_tag(self):
        dialog = TagDialog(self.db, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_tags()
    
    def edit_tag(self, tag):
        dialog = TagDialog(self.db, self, tag)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_tags()
    
    def delete_tag(self, tag_id):
        if QMessageBox.question(self, "Confirm", "Delete this tag?") == QMessageBox.StandardButton.Yes:
            self.db.delete_tag(tag_id)
            self.load_tags()


class ContactForm(QWidget):
    """Widget for adding/editing contact information."""
    contact_added = pyqtSignal()
    contact_updated = pyqtSignal()
    form_cleared = pyqtSignal()
    
    def __init__(self, db: Database, parent=None):
        super().__init__(parent)
        self.db = db
        self.current_contact_id: Optional[int] = None
        self.selected_tags: List[int] = []
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        self.title_label = QLabel("Add New Contact")
        self.title_label.setObjectName("headerLabel")
        layout.addWidget(self.title_label)
        
        form_layout = QVBoxLayout()
        form_layout.setSpacing(10)
        
        row1 = QHBoxLayout()
        self.name_input = QLineEdit(placeholderText="First Name *")
        self.surname_input = QLineEdit(placeholderText="Last Name")
        row1.addWidget(self.name_input)
        row1.addWidget(self.surname_input)
        form_layout.addLayout(row1)
        
        row2 = QHBoxLayout()
        self.company_input = QLineEdit(placeholderText="Company")
        self.position_input = QLineEdit(placeholderText="Position")
        row2.addWidget(self.company_input)
        row2.addWidget(self.position_input)
        form_layout.addLayout(row2)
        
        row3 = QHBoxLayout()
        self.email_input = QLineEdit(placeholderText="Email")
        self.phone_input = PhoneLineEdit()
        row3.addWidget(self.email_input)
        row3.addWidget(self.phone_input)
        form_layout.addLayout(row3)
        
        self.notes_input = QTextEdit(placeholderText="Notes...")
        self.notes_input.setMaximumHeight(80)
        form_layout.addWidget(self.notes_input)
        
        # Tags section
        tags_layout = QVBoxLayout()
        tags_header = QHBoxLayout()
        tags_header.addWidget(QLabel("Tags:"))
        manage_tags_btn = QPushButton("Manage Tags")
        manage_tags_btn.clicked.connect(self.manage_tags)
        tags_header.addStretch()
        tags_header.addWidget(manage_tags_btn)
        tags_layout.addLayout(tags_header)
        
        self.tags_container = QWidget()
        self.tags_layout = QHBoxLayout(self.tags_container)
        self.tags_layout.setContentsMargins(0, 0, 0, 0)
        self.tags_layout.setAlignment(Qt.AlignmentFlag.AlignLeft)
        tags_layout.addWidget(self.tags_container)
        form_layout.addLayout(tags_layout)
        
        layout.addLayout(form_layout)
        
        button_layout = QHBoxLayout()
        self.save_button = QPushButton("Save", objectName="primaryButton")
        self.save_button.clicked.connect(self.save_contact)
        self.clear_button = QPushButton("Clear")
        self.clear_button.clicked.connect(self.clear_form)
        self.cancel_button = QPushButton("Cancel", visible=False)
        self.cancel_button.clicked.connect(self.clear_form)
        
        button_layout.addWidget(self.save_button)
        button_layout.addWidget(self.clear_button)
        button_layout.addWidget(self.cancel_button)
        button_layout.addStretch()
        layout.addLayout(button_layout)
        layout.addStretch()
    
    def manage_tags(self):
        dialog = TagsManagerDialog(self.db, self)
        dialog.exec()
        self.load_available_tags()
    
    def load_available_tags(self):
        # Clear existing tag widgets
        while self.tags_layout.count():
            item = self.tags_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        all_tags = self.db.get_all_tags()
        for tag in all_tags:
            cb = QCheckBox(tag['name'])
            cb.setChecked(tag['id'] in self.selected_tags)
            cb.setStyleSheet(f"QCheckBox {{ color: {tag.get('color', '#808080')}; font-weight: bold; }}")
            cb.toggled.connect(lambda checked, tid=tag['id']: self.toggle_tag(tid, checked))
            self.tags_layout.addWidget(cb)
    
    def toggle_tag(self, tag_id: int, checked: bool):
        if checked and tag_id not in self.selected_tags:
            self.selected_tags.append(tag_id)
        elif not checked and tag_id in self.selected_tags:
            self.selected_tags.remove(tag_id)
    
    def save_contact(self):
        name = self.name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "Error", "First name is required")
            return
        
        email = self.email_input.text().strip()
        if email and not validate_email(email):
            QMessageBox.warning(self, "Error", "Invalid email")
            return
            
        data = {
            "name": name,
            "surname": self.surname_input.text().strip() or None,
            "company": self.company_input.text().strip() or None,
            "position": self.position_input.text().strip() or None,
            "email": email or None,
            "phone": self.phone_input.text().strip() or None,
            "notes": self.notes_input.toPlainText().strip() or None
        }
        
        if self.current_contact_id:
            if self.db.update_contact(self.current_contact_id, **data):
                # Update tags
                self.update_contact_tags(self.current_contact_id)
                QMessageBox.information(self, "Success", "Contact updated")
                self.contact_updated.emit()
                self.clear_form()
        else:
            contact_id = self.db.add_contact(**data)
            if contact_id:
                # Add tags
                self.update_contact_tags(contact_id)
                QMessageBox.information(self, "Success", "Contact added")
                self.contact_added.emit()
                self.clear_form()
    
    def update_contact_tags(self, contact_id: int):
        # Get current tags
        current_tags = [t['id'] for t in self.db.get_contact_tags(contact_id)]
        
        # Remove tags that are no longer selected
        for tag_id in current_tags:
            if tag_id not in self.selected_tags:
                self.db.untag_contact(contact_id, tag_id)
        
        # Add new tags
        for tag_id in self.selected_tags:
            if tag_id not in current_tags:
                self.db.tag_contact(contact_id, tag_id)
    
    def clear_form(self):
        self.name_input.clear()
        self.surname_input.clear()
        self.company_input.clear()
        self.position_input.clear()
        self.email_input.clear()
        self.phone_input.clear()
        self.notes_input.clear()
        self.current_contact_id = None
        self.selected_tags = []
        self.title_label.setText("Add New Contact")
        self.cancel_button.setVisible(False)
        self.load_available_tags()
        self.form_cleared.emit()
        
    def load_contact(self, contact_id: int):
        contact = self.db.get_contact(contact_id)
        if contact:
            self.current_contact_id = contact_id
            self.name_input.setText(contact['name'])
            self.surname_input.setText(contact['surname'] or "")
            self.company_input.setText(contact['company'] or "")
            self.position_input.setText(contact['position'] or "")
            self.email_input.setText(contact['email'] or "")
            self.phone_input.setText(contact['phone'] or "")
            self.notes_input.setPlainText(contact['notes'] or "")
            
            # Load tags
            tags = self.db.get_contact_tags(contact_id)
            self.selected_tags = [t['id'] for t in tags]
            self.load_available_tags()
            
            self.title_label.setText("Edit Contact")
            self.cancel_button.setVisible(True)


class ContactsTable(QWidget):
    """Widget for displaying contacts in a table."""
    contact_selected = pyqtSignal(int)
    contact_view_details = pyqtSignal(int)
    
    def __init__(self, db: Database, parent=None):
        super().__init__(parent)
        self.db = db
        self.contacts: List[Dict[str, Any]] = []
        self.setup_ui()
        self.load_contacts()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        search_layout = QHBoxLayout()
        self.search_input = QLineEdit(placeholderText="Search contacts...")
        self.search_input.textChanged.connect(self.filter_contacts)
        
        self.company_filter = QComboBox()
        self.company_filter.addItem("All Companies", None)
        self.company_filter.currentIndexChanged.connect(self.apply_filters)
        
        self.tag_filter = QComboBox()
        self.tag_filter.addItem("All Tags", None)
        self.tag_filter.currentIndexChanged.connect(self.apply_filters)
        
        search_layout.addWidget(self.search_input, stretch=2)
        search_layout.addWidget(self.company_filter, stretch=1)
        search_layout.addWidget(self.tag_filter, stretch=1)
        layout.addLayout(search_layout)
        
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(["Name", "Surname", "Company", "Position", "Tags", "Actions", "Details"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        layout.addWidget(self.table)
        
    def load_contacts(self):
        self.contacts = self.db.get_contacts_with_tags()
        if not isinstance(self.contacts, list): self.contacts = []
        self.update_filters()
        self.refresh_table()
        
    def update_filters(self):
        # Company filter
        current_company = self.company_filter.currentData()
        self.company_filter.blockSignals(True)
        self.company_filter.clear()
        self.company_filter.addItem("All Companies", None)
        companies = sorted(list(set(c['company'] for c in self.contacts if c['company'])))
        for comp in companies:
            self.company_filter.addItem(comp, comp)
        self.company_filter.setCurrentIndex(self.company_filter.findData(current_company) if current_company else 0)
        self.company_filter.blockSignals(False)
        
        # Tag filter
        current_tag = self.tag_filter.currentData()
        self.tag_filter.blockSignals(True)
        self.tag_filter.clear()
        self.tag_filter.addItem("All Tags", None)
        all_tags = self.db.get_all_tags()
        for tag in all_tags:
            self.tag_filter.addItem(tag['name'], tag['id'])
        self.tag_filter.setCurrentIndex(self.tag_filter.findData(current_tag) if current_tag else 0)
        self.tag_filter.blockSignals(False)
        
    def refresh_table(self, data=None):
        display_data = data if data is not None else self.contacts
        self.table.setRowCount(len(display_data))
        
        # Clear any existing cell widgets first
        self.table.clearContents()
        
        for i, c in enumerate(display_data):
            self.table.setItem(i, 0, QTableWidgetItem(c['name']))
            self.table.setItem(i, 1, QTableWidgetItem(c['surname'] or ""))
            self.table.setItem(i, 2, QTableWidgetItem(c['company'] or ""))
            self.table.setItem(i, 3, QTableWidgetItem(c['position'] or ""))
            
            # Tags display
            tags_widget = QWidget()
            tags_layout = QHBoxLayout(tags_widget)
            tags_layout.setContentsMargins(2, 2, 2, 2)
            tags_layout.setSpacing(4)
            tags_layout.setAlignment(Qt.AlignmentFlag.AlignLeft)
            for tag in c.get('tags', [])[:3]:  # Show max 3 tags
                tag_label = QLabel(tag['name'])
                tag_label.setStyleSheet(f"""
                    background-color: {tag.get('color', '#808080')};
                    color: white;
                    padding: 1px 4px;
                    border-radius: 3px;
                    font-size: 11px;
                """)
                tags_layout.addWidget(tag_label)
            if len(c.get('tags', [])) > 3:
                more_label = QLabel(f"+{len(c['tags']) - 3}")
                tags_layout.addWidget(more_label)
            self.table.setCellWidget(i, 4, tags_widget)
            
            # Actions - use QSignalMapper pattern with properties
            actions = QWidget()
            al = QHBoxLayout(actions)
            al.setContentsMargins(2, 2, 2, 2)
            edit = QPushButton("Edit")
            edit.setProperty("contactId", c['id'])
            edit.clicked.connect(self._on_edit_clicked)
            delete = QPushButton("Delete", objectName="dangerButton")
            delete.setProperty("contactId", c['id'])
            delete.clicked.connect(self._on_delete_clicked)
            al.addWidget(edit)
            al.addWidget(delete)
            self.table.setCellWidget(i, 5, actions)
            
            view = QPushButton("View")
            view.setProperty("contactId", c['id'])
            view.clicked.connect(self._on_view_clicked)
            self.table.setCellWidget(i, 6, view)
    
    def _on_edit_clicked(self):
        sender = self.sender()
        if sender:
            cid = sender.property("contactId")
            if cid:
                self.contact_selected.emit(cid)
    
    def _on_delete_clicked(self):
        sender = self.sender()
        if sender:
            cid = sender.property("contactId")
            if cid:
                self.delete_contact(cid)
    
    def _on_view_clicked(self):
        sender = self.sender()
        if sender:
            cid = sender.property("contactId")
            if cid:
                self.contact_view_details.emit(cid)
            
    def filter_contacts(self):
        self.apply_filters()
        
    def apply_filters(self):
        search = self.search_input.text().lower()
        company = self.company_filter.currentData()
        tag_id = self.tag_filter.currentData()
        
        filtered = self.contacts
        
        if search:
            filtered = [c for c in filtered if 
                       search in c['name'].lower() or 
                       (c.get('surname') and search in c['surname'].lower()) or
                       (c.get('company') and search in c['company'].lower())]
        
        if company:
            filtered = [c for c in filtered if c.get('company') == company]
        
        if tag_id:
            filtered = [c for c in filtered if any(t['id'] == tag_id for t in c.get('tags', []))]
        
        self.refresh_table(filtered)
        
    def delete_contact(self, cid):
        if QMessageBox.question(self, "Confirm", "Delete this contact?") == QMessageBox.StandardButton.Yes:
            self.db.delete_contact(cid)
            self.load_contacts()


class ContactDetailPage(QWidget):
    """Page for viewing contact details with tags, interactions, and reminders."""
    back_to_list = pyqtSignal()
    edit_requested = pyqtSignal(int)
    
    def __init__(self, db: Database, parent=None):
        super().__init__(parent)
        self.db = db
        self.contact_id: Optional[int] = None
        self.setup_ui()
        
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Header
        header = QHBoxLayout()
        self.name_label = QLabel("Contact Details", objectName="headerLabel")
        back_btn = QPushButton("Back to List")
        back_btn.clicked.connect(self.back_to_list.emit)
        edit_btn = QPushButton("Edit", objectName="primaryButton")
        edit_btn.clicked.connect(self.on_edit)
        header.addWidget(self.name_label)
        header.addStretch()
        header.addWidget(edit_btn)
        header.addWidget(back_btn)
        layout.addLayout(header)
        
        # Main content splitter
        splitter = QSplitter(Qt.Orientation.Vertical)
        
        # Info section
        info_group = QGroupBox("Information")
        il = QVBoxLayout(info_group)
        self.info_text = QLabel(wordWrap=True)
        self.info_text.setStyleSheet("font-size: 14px; line-height: 1.5; color: #eaeaea;")
        il.addWidget(self.info_text)
        
        # Tags section
        tags_layout = QHBoxLayout()
        tags_layout.addWidget(QLabel("Tags:"))
        self.tags_container = QWidget()
        self.tags_display = QHBoxLayout(self.tags_container)
        self.tags_display.setContentsMargins(0, 0, 0, 0)
        self.tags_display.setAlignment(Qt.AlignmentFlag.AlignLeft)
        tags_layout.addWidget(self.tags_container)
        tags_layout.addStretch()
        il.addLayout(tags_layout)
        splitter.addWidget(info_group)
        
        # Interactions section
        interactions_group = QGroupBox("Interaction History")
        int_layout = QVBoxLayout(interactions_group)
        self.history_table = QTableWidget()
        self.history_table.setColumnCount(4)
        self.history_table.setHorizontalHeaderLabels(["Date", "Type", "Notes", "Days Ago"])
        self.history_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.history_table.setAlternatingRowColors(True)
        int_layout.addWidget(self.history_table)
        splitter.addWidget(interactions_group)
        
        # Reminders section
        reminders_group = QGroupBox("Active Reminders")
        rem_layout = QVBoxLayout(reminders_group)
        self.reminders_table = QTableWidget()
        self.reminders_table.setColumnCount(4)
        self.reminders_table.setHorizontalHeaderLabels(["Title", "Date", "Recurring", "Actions"])
        self.reminders_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.reminders_table.setAlternatingRowColors(True)
        rem_layout.addWidget(self.reminders_table)
        splitter.addWidget(reminders_group)
        
        layout.addWidget(splitter)
    
    def on_edit(self):
        if self.contact_id:
            self.edit_requested.emit(self.contact_id)
    
    def load_contact(self, cid):
        self.contact_id = cid
        c = self.db.get_contact_with_details(cid)
        if not c:
            return
        
        self.name_label.setText(f"{c['name']} {c['surname'] or ''}")
        
        info_parts = [
            f"<b>Company:</b> {c['company'] or 'N/A'}",
            f"<b>Position:</b> {c['position'] or 'N/A'}",
            f"<b>Email:</b> {c['email'] or 'N/A'}",
            f"<b>Phone:</b> {c['phone'] or 'N/A'}",
            f"<b>Notes:</b><br>{c['notes'] or 'No notes'}"
        ]
        self.info_text.setText("<br>".join(info_parts))
        
        # Display tags
        while self.tags_display.count():
            item = self.tags_display.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        for tag in c.get('tags', []):
            tag_widget = TagWidget(tag)
            self.tags_display.addWidget(tag_widget)
        
        # Load interactions
        interactions = self.db.get_contact_interactions(cid)
        self.history_table.setRowCount(len(interactions))
        for i, inter in enumerate(interactions):
            self.history_table.setItem(i, 0, QTableWidgetItem(inter['interaction_date'][:10]))
            self.history_table.setItem(i, 1, QTableWidgetItem(inter['interaction_type']))
            self.history_table.setItem(i, 2, QTableWidgetItem(inter['description'] or ""))
            
            try:
                dt = datetime.strptime(inter['interaction_date'][:10], "%Y-%m-%d")
                days = (datetime.now() - dt).days
                item = QTableWidgetItem(f"{days} days ago")
                if days > 30:
                    item.setBackground(QBrush(QColor("#dc3545")))
                    item.setForeground(QBrush(QColor("white")))
                self.history_table.setItem(i, 3, item)
            except:
                self.history_table.setItem(i, 3, QTableWidgetItem("N/A"))
        
        # Load reminders
        reminders = self.db.get_contact_reminders(cid)
        self.reminders_table.setRowCount(len(reminders))
        for i, rem in enumerate(reminders):
            self.reminders_table.setItem(i, 0, QTableWidgetItem(rem['title']))
            self.reminders_table.setItem(i, 1, QTableWidgetItem(rem['reminder_date'][:16]))
            self.reminders_table.setItem(i, 2, QTableWidgetItem(
                f"Yes ({rem['recurrence_period']})" if rem['is_recurring'] else "No"
            ))
            
            complete_btn = QPushButton("Complete")
            complete_btn.clicked.connect(lambda checked, rid=rem['id']: self.complete_reminder(rid))
            self.reminders_table.setCellWidget(i, 3, complete_btn)
    
    def complete_reminder(self, rid):
        self.db.complete_reminder(rid)
        if self.contact_id:
            self.load_contact(self.contact_id)


class ContactsPage(QWidget):
    """Main contacts page combining form, table, and details."""
    def __init__(self, db: Database, parent=None):
        super().__init__(parent)
        self.db = db
        self.setup_ui()
    
    def setup_ui(self):
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.stack = QStackedWidget()
        
        self.list_view = QWidget()
        list_layout = QHBoxLayout(self.list_view)
        list_layout.setContentsMargins(20, 20, 20, 20)
        
        form_container = QFrame()
        form_container.setMaximumWidth(400)
        fl = QVBoxLayout(form_container)
        self.contact_form = ContactForm(self.db)
        fl.addWidget(self.contact_form)
        
        table_container = QFrame()
        tl = QVBoxLayout(table_container)
        tl.addWidget(QLabel("Contacts", objectName="headerLabel"))
        self.contacts_table = ContactsTable(self.db)
        tl.addWidget(self.contacts_table)
        
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.addWidget(form_container)
        splitter.addWidget(table_container)
        splitter.setSizes([350, 650])
        list_layout.addWidget(splitter)
        
        self.detail_view = ContactDetailPage(self.db)
        self.stack.addWidget(self.list_view)
        self.stack.addWidget(self.detail_view)
        self.main_layout.addWidget(self.stack)
        
        self.contact_form.contact_added.connect(self.contacts_table.load_contacts)
        self.contact_form.contact_updated.connect(self.on_contact_updated)
        self.contacts_table.contact_selected.connect(self.contact_form.load_contact)
        self.contacts_table.contact_view_details.connect(self.show_details)
        self.detail_view.back_to_list.connect(self.back_to_list)
        self.detail_view.edit_requested.connect(self.edit_contact)
    
    def on_contact_updated(self):
        self.contacts_table.load_contacts()
        self.stack.setCurrentIndex(0)
    
    def show_details(self, cid):
        self.detail_view.load_contact(cid)
        self.stack.setCurrentIndex(1)
    
    def back_to_list(self):
        self.stack.setCurrentIndex(0)
        self.contacts_table.load_contacts()
    
    def edit_contact(self, cid):
        self.stack.setCurrentIndex(0)
        self.contact_form.load_contact(cid)
    
    def refresh(self):
        self.contacts_table.load_contacts()


