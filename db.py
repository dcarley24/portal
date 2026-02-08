import sqlite3
import datetime
import json
import os

DB_NAME = os.environ.get('DB_PATH', 'app.db')

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    c = conn.cursor()

    # Courses
    c.execute('''
        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Modules
    c.execute('''
        CREATE TABLE IF NOT EXISTS modules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_id INTEGER,
            title TEXT NOT NULL,
            description TEXT,
            kaltura_embed_html TEXT,
            publish_status INTEGER DEFAULT 0, -- 0=Draft, 1=Published
            transcript_text TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (course_id) REFERENCES courses (id)
        )
    ''')

    # AI Artifacts
    c.execute('''
        CREATE TABLE IF NOT EXISTS ai_artifacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            module_id INTEGER,
            summary_text TEXT,
            chapters_json TEXT, -- JSON list of objects
            takeaways_json TEXT, -- JSON list of strings
            quiz_json TEXT, -- JSON list of quiz objects
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (module_id) REFERENCES modules (id)
        )
    ''')

    # Analytics Events
    c.execute('''
        CREATE TABLE IF NOT EXISTS analytics_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            module_id INTEGER,
            event_type TEXT NOT NULL,
            event_value TEXT,
            position_seconds REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (module_id) REFERENCES modules (id)
        )
    ''')
    
    conn.commit()
    conn.close()

def seed_data():
    conn = get_db_connection()
    c = conn.cursor()
    
    # Check if empty
    c.execute('SELECT count(*) FROM courses')
    if c.fetchone()[0] > 0:
        conn.close()
        return

    print("Seeding database...")
    
    # Create 1 Course
    c.execute('INSERT INTO courses (title, description) VALUES (?, ?)', 
              ('Digital Transformation in IT', 'A comprehensive guide to modernizing IT infrastructure.'))
    course_id = c.lastrowid

    # Create 3 Modules
    sample_transcript = """
    Welcome to this module. In this section, we will discuss the importance of cloud migration. 
    First, scalability is a key factor. Unlike on-premise servers, cloud resources can expand instantly.
    Next, we cover cost efficiency. Pay for what you use is the new model.
    Finally, security. Cloud providers invest heavily in compliance. 
    Summary: Cloud is scalable, cost-effective, and secure.
    """
    
    modules = [
        ('Module 1: The Cloud Shift', 'Understanding the move from on-prem to cloud.', sample_transcript),
        ('Module 2: Automation Bascis', 'Introduction to CI/CD and infrastructure as code.', sample_transcript),
        ('Module 3: Security Compliance', 'Staying safe in a distributed environment.', sample_transcript)
    ]

    for title, desc, transcript in modules:
        c.execute('''
            INSERT INTO modules (course_id, title, description, transcript_text, publish_status, kaltura_embed_html)
            VALUES (?, ?, ?, ?, 0, "")
        ''', (course_id, title, desc, transcript))

    conn.commit()
    conn.close()

if __name__ == '__main__':
    init_db()
    seed_data()
    print("Database initialized and seeded.")
