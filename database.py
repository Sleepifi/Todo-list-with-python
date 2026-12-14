import sqlite3
from datetime import datetime

from models import Task, Event


def so(m):
    print(f"error:{m}")

class Database:

    def __init__(self, filename="smart_planner.db"):
        self.filename = filename

    def connect(self):
        connection = sqlite3.connect(self.filename)
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def table_exist(self, name):
        connection = self.connect()
        try:
            cursor = connection.cursor()
            result = cursor.execute(
                """
                SELECT name
                FROM sqlite_master
                WHERE type = 'table' AND name = ?
                """,
                (name,)
            ).fetchone()
        finally:
            connection.close()

        return result is not None

    def create_table(self):
        connection = self.connect()
        try:
            cursor = connection.cursor()
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                priority INTEGER NOT NULL,
                duration INTEGER NOT NULL,
                deadline TEXT NOT NULL,
                status TEXT NOT NULL
            )
            """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS events(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id INTEGER NOT NULL,
                start TEXT NOT NULL,
                end TEXT NOT NULL,
                FOREIGN KEY(task_id) REFERENCES tasks(id) ON DELETE CASCADE
            )
            """)
        except sqlite3.Error:
            connection.rollback()
            raise
        else:
            connection.commit()
        finally:
            connection.close()

    def get_tasks(self):
        connection = self.connect()
        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT id, title, priority, duration, deadline, status
                FROM tasks
            """)

            rows = cursor.fetchall()

            tasks = []

            for row in rows:
                task = Task(
                    task_id=row[0],
                    title=row[1],
                    priority=row[2],
                    duration=row[3],
                    deadline=datetime.fromisoformat(row[4]),
                    status=row[5]
                )

                tasks.append(task)

        finally:
            connection.close()

        return tasks

    def get_events(self):
        connection = self.connect()
        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT id, task_id, start, end
                FROM events
            """)

            rows = cursor.fetchall()

            events = []

            for row in rows:
                event = Event(
                    event_id=row[0],
                    task_id=row[1],
                    start=datetime.fromisoformat(row[2]),
                    end=datetime.fromisoformat(row[3])
                )

                events.append(event)

        finally:
            connection.close()

        return events

    def get_db(self):
        tasks = self.get_tasks()
        events = self.get_events()

        return tasks, events

    def add_task(self, task):
        connection = self.connect()

        try:
            cursor = connection.cursor()
            cursor.execute("""
                INSERT INTO tasks
                (title, priority, duration, deadline, status)
                VALUES (?, ?, ?, ?, ?)
            """, (
                task.title,
                task.priority,
                task.duration,
                task.deadline.isoformat(),
                task.status
            ))

            connection.commit()

            task_id = cursor.lastrowid
            task.task_id = task_id

            return task_id

        except sqlite3.Error:
            connection.rollback()
            raise

        finally:
            connection.close()

    def add_event(self, event):
        connection = self.connect()

        try:
            cursor = connection.cursor()
            cursor.execute("""
                INSERT INTO events
                (task_id, start, end)
                VALUES (?, ?, ?)
            """, (
                event.task_id,
                event.start.isoformat(),
                event.end.isoformat()
            ))

            connection.commit()

            event_id = cursor.lastrowid
            event.event_id = event_id

            return event_id
        
        except sqlite3.Error:
            connection.rollback()
            raise
        finally:
            connection.close()

    def update_thing(self, db: str, column: str, value, record_id: int):
        white_list = {
            "tasks": {"title", "priority", "duration", "deadline", "status"},
            "events": {"task_id", "start", "end"},
        }
        iso_formats_columns = {"deadline", "start", "end"}

        if db not in white_list or column not in white_list[db]:
            raise ValueError("Недопустимая таблица или колонка")         
        
        if column in iso_formats_columns:
            if not isinstance(value,datetime): 
                raise TypeError("Для этого поля ожидается datetime")
            
            value=value.isoformat()
        cmd = f"UPDATE {db} SET {column} = ? WHERE id = ?"
        
        connection = self.connect()
        try:
            cursor = connection.cursor()
            
            cursor.execute(cmd, (value, record_id))
            if cursor.rowcount == 0:
                raise ValueError(f"Запись с id:{record_id} не найдена")
        except sqlite3.Error:
            connection.rollback()
            raise
        else:
            connection.commit()
        finally:
            connection.close()

    def delete_thing(self, db: str, record_id: int):
        white_list = {"events", "tasks"}

        if db not in white_list:
            raise ValueError("Недопустимая таблица")
        
        cmd = f"DELETE FROM {db} WHERE id = ?"

        connection = self.connect()

        try:
            cursor = connection.cursor()
            cursor.execute(cmd, (record_id,))

            if cursor.rowcount == 0:
                raise ValueError(f"Запись с id:{record_id} не найдена")
        except sqlite3.Error:
            connection.rollback()
            raise
        else:
            connection.commit()
        finally:
            connection.close()
