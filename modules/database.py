import sqlite3
import os
from datetime import datetime


DB_PATH = os.path.join("database", "notebook.db")


class Database:
    def __init__(self, db_path=DB_PATH):
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self._create_tables()

    def _create_tables(self):
        c = self.conn.cursor()
        c.execute(
            """
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date DATETIME,
                drawing_path TEXT,
                voice_path TEXT
            )
            """
        )
        c.execute(
            """
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER,
                note_text TEXT
            )
            """
        )
        c.execute(
            """
            CREATE TABLE IF NOT EXISTS equations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER,
                equation TEXT,
                solution TEXT
            )
            """
        )
        self.conn.commit()

    def insert_session(self, drawing_path=None, voice_path=None):
        c = self.conn.cursor()
        c.execute(
            "INSERT INTO sessions(date, drawing_path, voice_path) VALUES (?, ?, ?)",
            (datetime.now(), drawing_path, voice_path),
        )
        self.conn.commit()
        return c.lastrowid

    def insert_note(self, session_id, text):
        c = self.conn.cursor()
        c.execute(
            "INSERT INTO notes(session_id, note_text) VALUES (?, ?)",
            (session_id, text),
        )
        self.conn.commit()
        return c.lastrowid

    def insert_equation(self, session_id, equation, solution):
        c = self.conn.cursor()
        c.execute(
            "INSERT INTO equations(session_id, equation, solution) VALUES (?, ?, ?)",
            (session_id, equation, solution),
        )
        self.conn.commit()
        return c.lastrowid
