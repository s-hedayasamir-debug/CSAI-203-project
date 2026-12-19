from datetime import datetime
from core.file_singleton import FileManager
from models.activity_log import ActivityLog

FILE = "activity_logs.csv"


class ActivityLogRepository:
    def __init__(self):
        self.fm = FileManager()

    def _rows(self):
        return self.fm.read_csv(FILE)

    def get_by_project(self, project_id):
        logs = [ActivityLog(int(r["id"]), int(r["project_id"]), int(r["user_id"]), r["action"],
                            r["details"], r["created_at"])
                for r in self._rows() if int(r["project_id"]) == project_id]
        return sorted(logs, key=lambda l: l.id, reverse=True)

    def add(self, project_id, user_id, action, details=""):
        rows = self._rows()
        new_id = max([int(r["id"]) for r in rows], default=0) + 1
        log = ActivityLog(new_id, project_id, user_id, action, details,
                          datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        rows.append(log.to_row())
        self.fm.write_csv(FILE, ActivityLog.FIELDS, rows)
        return log
