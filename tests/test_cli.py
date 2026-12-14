import subprocess
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from database import Database


class AddTaskTests(unittest.TestCase):
    def test_retries_invalid_duration_and_deadline_before_saving(self):
        entry_point = Path(__file__).resolve().parents[1] / "main.py"
        answers = [
            "2", "План проекта", "5",
            "0", "-10", "полчаса", str(2**63), "30",
            "2027-02-29 18:30", "2027-02-28 25:00", "2027-02-28 18:30",
            "ToDo", "5",
        ]

        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run(
                [sys.executable, "-X", "utf8", str(entry_point)],
                cwd=directory,
                input="\n".join(answers) + "\n",
                capture_output=True,
                encoding="utf-8",
                timeout=10,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            tasks = Database(Path(directory) / "smart_planner.db").get_tasks()

        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0].title, "План проекта")
        self.assertEqual(tasks[0].duration, 30)
        self.assertEqual(tasks[0].deadline, datetime(2027, 2, 28, 18, 30))
