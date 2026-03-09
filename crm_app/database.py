"""
Database module for the Personal CRM application.
Handles SQLite database connection and schema management.
"""

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any, Tuple


class Database:
    """SQLite database manager for the CRM application."""
    
    def __init__(self, db_path: str = "crm.db"):
        """Initialize database connection and create tables if needed."""
        self.db_path = db_path
        self.connection: Optional[sqlite3.Connection] = None
        self.connect()
        self.create_tables()
    
    def connect(self) -> None:
        """Establish database connection."""
        self.connection = sqlite3.connect(self.db_path)
        self.connection.row_factory = sqlite3.Row
    
    def close(self) -> None:
        """Close database connection."""
        if self.connection:
            self.connection.close()
            self.connection = None
    
    def create_tables(self) -> None:
        """Create database tables if they don't exist."""
        cursor = self.connection.cursor()
        
        # Contacts table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS contacts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                surname TEXT,
                company TEXT,
                position TEXT,
                email TEXT,
                phone TEXT,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Tags table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tags (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                color TEXT DEFAULT '#808080',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Contact-Tags junction table (many-to-many relationship)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS contact_tags (
                contact_id INTEGER NOT NULL,
                tag_id INTEGER NOT NULL,
                PRIMARY KEY (contact_id, tag_id),
                FOREIGN KEY (contact_id) REFERENCES contacts(id) ON DELETE CASCADE,
                FOREIGN KEY (tag_id) REFERENCES tags(id) ON DELETE CASCADE
            )
        ''')
        
        # Interactions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS interactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                contact_id INTEGER NOT NULL,
                interaction_type TEXT NOT NULL,
                description TEXT,
                interaction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (contact_id) REFERENCES contacts(id) ON DELETE CASCADE
            )
        ''')
        
        # Reminders table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS reminders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                contact_id INTEGER,
                title TEXT NOT NULL,
                description TEXT,
                reminder_date TIMESTAMP NOT NULL,
                is_recurring BOOLEAN DEFAULT 0,
                recurrence_period TEXT, -- 'daily', 'weekly', 'monthly'
                is_completed BOOLEAN DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (contact_id) REFERENCES contacts(id) ON DELETE SET NULL
            )
        ''')
        
        # Create indexes for better performance
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_contacts_name ON contacts(name)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_contacts_surname ON contacts(surname)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_contacts_company ON contacts(company)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_contact_tags_contact ON contact_tags(contact_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_contact_tags_tag ON contact_tags(tag_id)')
        
        self.connection.commit()
    
    # Contact CRUD operations
    def add_contact(self, name: str, surname: str = None, company: str = None,
                    position: str = None, email: str = None, phone: str = None,
                    notes: str = None) -> int:
        """Add a new contact and return its ID."""
        cursor = self.connection.cursor()
        cursor.execute('''
            INSERT INTO contacts (name, surname, company, position, email, phone, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (name, surname, company, position, email, phone, notes))
        self.connection.commit()
        return cursor.lastrowid
    
    def get_contact(self, contact_id: int) -> Optional[Dict[str, Any]]:
        """Get a contact by ID."""
        cursor = self.connection.cursor()
        cursor.execute('SELECT * FROM contacts WHERE id = ?', (contact_id,))
        row = cursor.fetchone()
        return dict(row) if row else None
    
    def get_all_contacts(self) -> List[Dict[str, Any]]:
        """Get all contacts."""
        cursor = self.connection.cursor()
        cursor.execute('SELECT * FROM contacts ORDER BY name, surname')
        return [dict(row) for row in cursor.fetchall()]
    
    def search_contacts(self, search_term: str) -> List[Dict[str, Any]]:
        """Search contacts by name, surname, company, or email."""
        cursor = self.connection.cursor()
        search_pattern = f'%{search_term}%'
        cursor.execute('''
            SELECT * FROM contacts 
            WHERE name LIKE ? OR surname LIKE ? OR company LIKE ? 
            OR email LIKE ? OR phone LIKE ?
            ORDER BY name, surname
        ''', (search_pattern, search_pattern, search_pattern, search_pattern, search_pattern))
        return [dict(row) for row in cursor.fetchall()]
    
    def filter_contacts(self, company: str = None, tag_id: int = None) -> List[Dict[str, Any]]:
        """Filter contacts by company or tag."""
        cursor = self.connection.cursor()
        
        if tag_id:
            cursor.execute('''
                SELECT c.* FROM contacts c
                JOIN contact_tags ct ON c.id = ct.contact_id
                WHERE ct.tag_id = ?
                ORDER BY c.name, c.surname
            ''', (tag_id,))
        elif company:
            cursor.execute('''
                SELECT * FROM contacts WHERE company LIKE ?
                ORDER BY name, surname
            ''', (f'%{company}%',))
        else:
            return self.get_all_contacts()
        
        return [dict(row) for row in cursor.fetchall()]
    
    def update_contact(self, contact_id: int, **kwargs) -> bool:
        """Update a contact's information."""
        if not kwargs:
            return False
        
        fields = []
        values = []
        for key, value in kwargs.items():
            if key in ['name', 'surname', 'company', 'position', 'email', 'phone', 'notes']:
                fields.append(f'{key} = ?')
                values.append(value)
        
        if not fields:
            return False
        
        fields.append('updated_at = CURRENT_TIMESTAMP')
        values.append(contact_id)
        
        cursor = self.connection.cursor()
        cursor.execute(f'''
            UPDATE contacts SET {', '.join(fields)} WHERE id = ?
        ''', values)
        self.connection.commit()
        return cursor.rowcount > 0
    
    def delete_contact(self, contact_id: int) -> bool:
        """Delete a contact."""
        cursor = self.connection.cursor()
        cursor.execute('DELETE FROM contacts WHERE id = ?', (contact_id,))
        self.connection.commit()
        return cursor.rowcount > 0
    
    # Tag operations
    def add_tag(self, name: str, color: str = '#808080') -> int:
        """Add a new tag and return its ID."""
        cursor = self.connection.cursor()
        try:
            cursor.execute('INSERT INTO tags (name, color) VALUES (?, ?)', (name, color))
            self.connection.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            # Tag already exists
            cursor.execute('SELECT id FROM tags WHERE name = ?', (name,))
            return cursor.fetchone()[0]
    
    def get_all_tags(self) -> List[Dict[str, Any]]:
        """Get all tags."""
        cursor = self.connection.cursor()
        cursor.execute('SELECT * FROM tags ORDER BY name')
        return [dict(row) for row in cursor.fetchall()]
    
    def get_contact_tags(self, contact_id: int) -> List[Dict[str, Any]]:
        """Get all tags for a contact."""
        cursor = self.connection.cursor()
        cursor.execute('''
            SELECT t.* FROM tags t
            JOIN contact_tags ct ON t.id = ct.tag_id
            WHERE ct.contact_id = ?
        ''', (contact_id,))
        return [dict(row) for row in cursor.fetchall()]
    
    def tag_contact(self, contact_id: int, tag_id: int) -> bool:
        """Associate a tag with a contact."""
        cursor = self.connection.cursor()
        try:
            cursor.execute('''
                INSERT INTO contact_tags (contact_id, tag_id) VALUES (?, ?)
            ''', (contact_id, tag_id))
            self.connection.commit()
            return True
        except sqlite3.IntegrityError:
            return False
    
    def untag_contact(self, contact_id: int, tag_id: int) -> bool:
        """Remove a tag from a contact."""
        cursor = self.connection.cursor()
        cursor.execute('''
            DELETE FROM contact_tags WHERE contact_id = ? AND tag_id = ?
        ''', (contact_id, tag_id))
        self.connection.commit()
        return cursor.rowcount > 0
    
    def delete_tag(self, tag_id: int) -> bool:
        """Delete a tag."""
        cursor = self.connection.cursor()
        cursor.execute('DELETE FROM tags WHERE id = ?', (tag_id,))
        self.connection.commit()
        return cursor.rowcount > 0
    
    def update_tag(self, tag_id: int, name: str = None, color: str = None) -> bool:
        """Update a tag's name or color."""
        fields = []
        values = []
        
        if name is not None:
            fields.append('name = ?')
            values.append(name)
        
        if color is not None:
            fields.append('color = ?')
            values.append(color)
        
        if not fields:
            return False
        
        values.append(tag_id)
        
        cursor = self.connection.cursor()
        try:
            cursor.execute(f'''
                UPDATE tags SET {', '.join(fields)} WHERE id = ?
            ''', values)
            self.connection.commit()
            return cursor.rowcount > 0
        except sqlite3.IntegrityError:
            return False
    
    def get_contacts_with_tags(self) -> List[Dict[str, Any]]:
        """Get all contacts with their tags."""
        cursor = self.connection.cursor()
        cursor.execute('''
            SELECT c.*, GROUP_CONCAT(t.id || ':' || t.name || ':' || COALESCE(t.color, '#808080')) as tags_str
            FROM contacts c
            LEFT JOIN contact_tags ct ON c.id = ct.contact_id
            LEFT JOIN tags t ON ct.tag_id = t.id
            GROUP BY c.id
            ORDER BY c.name, c.surname
        ''')
        results = []
        for row in cursor.fetchall():
            contact = dict(row)
            # Parse tags string into list of dicts
            tags = []
            if contact.get('tags_str'):
                for tag_str in contact['tags_str'].split(','):
                    parts = tag_str.split(':')
                    if len(parts) >= 3:
                        tags.append({'id': int(parts[0]), 'name': parts[1], 'color': parts[2]})
            contact['tags'] = tags
            del contact['tags_str']
            results.append(contact)
        return results
    
    def get_contact_with_details(self, contact_id: int) -> Optional[Dict[str, Any]]:
        """Get a contact with all details including tags."""
        cursor = self.connection.cursor()
        cursor.execute('''
            SELECT c.*, GROUP_CONCAT(t.id || ':' || t.name || ':' || COALESCE(t.color, '#808080')) as tags_str
            FROM contacts c
            LEFT JOIN contact_tags ct ON c.id = ct.contact_id
            LEFT JOIN tags t ON ct.tag_id = t.id
            WHERE c.id = ?
            GROUP BY c.id
        ''', (contact_id,))
        row = cursor.fetchone()
        if not row:
            return None
        
        contact = dict(row)
        tags = []
        if contact.get('tags_str'):
            for tag_str in contact['tags_str'].split(','):
                parts = tag_str.split(':')
                if len(parts) >= 3:
                    tags.append({'id': int(parts[0]), 'name': parts[1], 'color': parts[2]})
        contact['tags'] = tags
        if 'tags_str' in contact:
            del contact['tags_str']
        return contact
    
    def get_contact_reminders(self, contact_id: int, include_completed: bool = False) -> List[Dict[str, Any]]:
        """Get all reminders for a specific contact."""
        cursor = self.connection.cursor()
        if include_completed:
            cursor.execute('''
                SELECT * FROM reminders WHERE contact_id = ? ORDER BY reminder_date DESC
            ''', (contact_id,))
        else:
            cursor.execute('''
                SELECT * FROM reminders WHERE contact_id = ? AND is_completed = 0 ORDER BY reminder_date DESC
            ''', (contact_id,))
        return [dict(row) for row in cursor.fetchall()]
    
    # Interaction operations
    def add_interaction(self, contact_id: int, interaction_type: str, 
                        description: str = None) -> int:
        """Add an interaction with a contact."""
        cursor = self.connection.cursor()
        cursor.execute('''
            INSERT INTO interactions (contact_id, interaction_type, description)
            VALUES (?, ?, ?)
        ''', (contact_id, interaction_type, description))
        self.connection.commit()
        return cursor.lastrowid
    
    def get_interaction(self, interaction_id: int) -> Optional[Dict[str, Any]]:
        """Get an interaction by ID."""
        cursor = self.connection.cursor()
        cursor.execute('''
            SELECT i.*, c.name || ' ' || COALESCE(c.surname, '') as contact_name
            FROM interactions i
            LEFT JOIN contacts c ON i.contact_id = c.id
            WHERE i.id = ?
        ''', (interaction_id,))
        row = cursor.fetchone()
        return dict(row) if row else None
    
    def get_contact_interactions(self, contact_id: int) -> List[Dict[str, Any]]:
        """Get all interactions for a contact."""
        cursor = self.connection.cursor()
        cursor.execute('''
            SELECT i.*, c.name || ' ' || COALESCE(c.surname, '') as contact_name
            FROM interactions i
            LEFT JOIN contacts c ON i.contact_id = c.id
            WHERE i.contact_id = ?
            ORDER BY i.interaction_date DESC
        ''', (contact_id,))
        return [dict(row) for row in cursor.fetchall()]
    
    def get_all_interactions(self) -> List[Dict[str, Any]]:
        """Get all interactions with contact names."""
        cursor = self.connection.cursor()
        cursor.execute('''
            SELECT i.*, c.name || ' ' || COALESCE(c.surname, '') as contact_name,
                   c.name, c.surname
            FROM interactions i
            LEFT JOIN contacts c ON i.contact_id = c.id
            ORDER BY i.interaction_date DESC
        ''')
        return [dict(row) for row in cursor.fetchall()]
    
    def search_interactions(self, search_term: str) -> List[Dict[str, Any]]:
        """Search interactions by description or contact name."""
        cursor = self.connection.cursor()
        search_pattern = f'%{search_term}%'
        cursor.execute('''
            SELECT i.*, c.name || ' ' || COALESCE(c.surname, '') as contact_name,
                   c.name, c.surname
            FROM interactions i
            LEFT JOIN contacts c ON i.contact_id = c.id
            WHERE i.description LIKE ? OR i.interaction_type LIKE ?
            OR c.name LIKE ? OR c.surname LIKE ?
            ORDER BY i.interaction_date DESC
        ''', (search_pattern, search_pattern, search_pattern, search_pattern))
        return [dict(row) for row in cursor.fetchall()]
    
    def update_interaction(self, interaction_id: int, interaction_type: str = None,
                          description: str = None) -> bool:
        """Update an interaction."""
        fields = []
        values = []
        
        if interaction_type is not None:
            fields.append('interaction_type = ?')
            values.append(interaction_type)
        
        if description is not None:
            fields.append('description = ?')
            values.append(description)
        
        if not fields:
            return False
        
        values.append(interaction_id)
        
        cursor = self.connection.cursor()
        cursor.execute(f'''
            UPDATE interactions SET {', '.join(fields)} WHERE id = ?
        ''', values)
        self.connection.commit()
        return cursor.rowcount > 0
    
    def delete_interaction(self, interaction_id: int) -> bool:
        """Delete an interaction."""
        cursor = self.connection.cursor()
        cursor.execute('DELETE FROM interactions WHERE id = ?', (interaction_id,))
        self.connection.commit()
        return cursor.rowcount > 0
    
    # Reminder operations
    def add_reminder(self, title: str, reminder_date: str, contact_id: int = None,
                     description: str = None, is_recurring: bool = False,
                     recurrence_period: str = None) -> int:
        """Add a reminder."""
        cursor = self.connection.cursor()
        cursor.execute('''
            INSERT INTO reminders (contact_id, title, description, reminder_date, is_recurring, recurrence_period)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (contact_id, title, description, reminder_date, is_recurring, recurrence_period))
        self.connection.commit()
        return cursor.lastrowid
    
    def get_reminders_by_status(self, status: str) -> List[Dict[str, Any]]:
        """Get reminders by status: 'pending', 'past', 'completed'."""
        cursor = self.connection.cursor()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        if status == 'completed':
            query = "SELECT r.*, c.name || ' ' || COALESCE(c.surname, '') as contact_name FROM reminders r LEFT JOIN contacts c ON r.contact_id = c.id WHERE r.is_completed = 1 ORDER BY r.reminder_date DESC"
        elif status == 'past':
            query = "SELECT r.*, c.name || ' ' || COALESCE(c.surname, '') as contact_name FROM reminders r LEFT JOIN contacts c ON r.contact_id = c.id WHERE r.is_completed = 0 AND r.reminder_date < ? ORDER BY r.reminder_date ASC"
            cursor.execute(query, (now,))
            return [dict(row) for row in cursor.fetchall()]
        else: # pending
            query = "SELECT r.*, c.name || ' ' || COALESCE(c.surname, '') as contact_name FROM reminders r LEFT JOIN contacts c ON r.contact_id = c.id WHERE r.is_completed = 0 AND r.reminder_date >= ? ORDER BY r.reminder_date ASC"
            cursor.execute(query, (now,))
            return [dict(row) for row in cursor.fetchall()]
            
        cursor.execute(query)
        return [dict(row) for row in cursor.fetchall()]
    
    def get_all_reminders(self, include_completed: bool = False) -> List[Dict[str, Any]]:
        """Get all reminders."""
        cursor = self.connection.cursor()
        if include_completed:
            cursor.execute('''
                SELECT r.*, c.name, c.surname FROM reminders r
                LEFT JOIN contacts c ON r.contact_id = c.id
                ORDER BY r.reminder_date
            ''')
        else:
            cursor.execute('''
                SELECT r.*, c.name, c.surname FROM reminders r
                LEFT JOIN contacts c ON r.contact_id = c.id
                WHERE r.is_completed = 0
                ORDER BY r.reminder_date
            ''')
        return [dict(row) for row in cursor.fetchall()]
    
    def complete_reminder(self, reminder_id: int) -> bool:
        """Mark a reminder as completed."""
        cursor = self.connection.cursor()
        cursor.execute('''
            UPDATE reminders SET is_completed = 1 WHERE id = ?
        ''', (reminder_id,))
        self.connection.commit()
        return cursor.rowcount > 0
    
    def delete_reminder(self, reminder_id: int) -> bool:
        """Delete a reminder."""
        cursor = self.connection.cursor()
        cursor.execute('DELETE FROM reminders WHERE id = ?', (reminder_id,))
        self.connection.commit()
        return cursor.rowcount > 0
    
    # Dashboard statistics methods
    def get_total_contacts(self) -> int:
        """Get total number of contacts."""
        cursor = self.connection.cursor()
        cursor.execute('SELECT COUNT(*) FROM contacts')
        return cursor.fetchone()[0]
    
    def get_contacts_added_this_month(self) -> int:
        """Get number of contacts added this month."""
        cursor = self.connection.cursor()
        cursor.execute('''
            SELECT COUNT(*) FROM contacts 
            WHERE strftime('%Y-%m', created_at) = strftime('%Y-%m', 'now')
        ''')
        return cursor.fetchone()[0]
    
    def get_interactions_this_month(self) -> int:
        """Get number of interactions this month."""
        cursor = self.connection.cursor()
        cursor.execute('''
            SELECT COUNT(*) FROM interactions 
            WHERE strftime('%Y-%m', interaction_date) = strftime('%Y-%m', 'now')
        ''')
        return cursor.fetchone()[0]
    
    def get_overdue_reminders_count(self) -> int:
        """Get number of overdue reminders."""
        cursor = self.connection.cursor()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute('''
            SELECT COUNT(*) FROM reminders 
            WHERE is_completed = 0 AND reminder_date < ?
        ''', (now,))
        return cursor.fetchone()[0]
    
    def get_most_interacted_contacts(self, limit: int = 5) -> List[Dict[str, Any]]:
        """Get contacts with most interactions."""
        cursor = self.connection.cursor()
        cursor.execute('''
            SELECT c.id, c.name, c.surname, COUNT(i.id) as interaction_count
            FROM contacts c
            JOIN interactions i ON c.id = i.contact_id
            GROUP BY c.id
            ORDER BY interaction_count DESC
            LIMIT ?
        ''', (limit,))
        return [dict(row) for row in cursor.fetchall()]
    
    def get_inactive_contacts(self, days: int = 30) -> List[Dict[str, Any]]:
        """Get contacts who haven't been interacted with in X days."""
        cursor = self.connection.cursor()
        cursor.execute('''
            SELECT c.id, c.name, c.surname, MAX(i.interaction_date) as last_interaction
            FROM contacts c
            LEFT JOIN interactions i ON c.id = i.contact_id
            GROUP BY c.id
            HAVING last_interaction IS NULL OR date(last_interaction) < date('now', ?)
            ORDER BY last_interaction ASC
        ''', (f'-{days} days',))
        return [dict(row) for row in cursor.fetchall()]
    
    def get_interactions_by_month(self, months: int = 6) -> List[Dict[str, Any]]:
        """Get interaction counts by month for the last N months."""
        cursor = self.connection.cursor()
        cursor.execute('''
            SELECT strftime('%Y-%m', interaction_date) as month, COUNT(*) as count
            FROM interactions
            WHERE interaction_date >= date('now', ?)
            GROUP BY strftime('%Y-%m', interaction_date)
            ORDER BY month ASC
        ''', (f'-{months} months',))
        return [dict(row) for row in cursor.fetchall()]
    
    def get_interactions_by_type(self) -> List[Dict[str, Any]]:
        """Get interaction counts by type."""
        cursor = self.connection.cursor()
        cursor.execute('''
            SELECT interaction_type, COUNT(*) as count
            FROM interactions
            GROUP BY interaction_type
            ORDER BY count DESC
        ''')
        return [dict(row) for row in cursor.fetchall()]
    
    def get_tag_distribution(self) -> List[Dict[str, Any]]:
        """Get contact count by tag."""
        cursor = self.connection.cursor()
        cursor.execute('''
            SELECT t.id, t.name, t.color, COUNT(ct.contact_id) as contact_count
            FROM tags t
            LEFT JOIN contact_tags ct ON t.id = ct.tag_id
            GROUP BY t.id
            ORDER BY contact_count DESC
        ''')
        return [dict(row) for row in cursor.fetchall()]


# Global database instance
_db: Optional[Database] = None


def get_database(db_path: str = "crm.db") -> Database:
    """Get or create the global database instance."""
    global _db
    if _db is None:
        _db = Database(db_path)
    return _db
