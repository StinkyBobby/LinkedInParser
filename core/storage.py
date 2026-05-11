import sqlite3
from pathlib import Path

from models.vacancy import Vacancy


class Storage:
    def __init__(self, db_path: str = "data/vacancies.db") -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS vacancies (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    company TEXT NOT NULL,
                    location TEXT,
                    link TEXT UNIQUE,
                    description TEXT,
                    seniority_level TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            # UNIQUE на link — не храним дубликаты

    def save_vacancy(self, vacancy: Vacancy) -> bool:
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute(
                    """
                    INSERT INTO vacancies (title, company, location, link, description, seniority_level)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        vacancy.title,
                        vacancy.company,
                        vacancy.location,
                        vacancy.link,
                        vacancy.description,
                        vacancy.seniority_level,
                    ),
                )
            return True
        except sqlite3.IntegrityError:
            return False

    def get_all(self) -> list[dict]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row  # Результат как словарь
            rows = conn.execute("SELECT * FROM vacancies ORDER BY created_at DESC").fetchall()
            return [dict(row) for row in rows]

    def count(self) -> int:
        with sqlite3.connect(self.db_path) as conn:
            result = conn.execute("SELECT COUNT(*) FROM vacancies").fetchone()
            return result[0]
