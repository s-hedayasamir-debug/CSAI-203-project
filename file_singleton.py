import csv
import os


class FileManager:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.data_dir = os.environ.get("KANBAN_DATA_DIR", "data")
        return cls._instance

    def path(self, filename):
        return os.path.join(self.data_dir, filename)

    def read_csv(self, filename):
        p = self.path(filename)
        if not os.path.exists(p):
            return []
        with open(p, newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))

    def write_csv(self, filename, fieldnames, rows):
        with open(self.path(filename), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=fieldnames)
            w.writeheader()
            w.writerows(rows)
